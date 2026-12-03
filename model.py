"""Bài 10B • Hệ SI, ngoại lực F0 cos(ωt)."""
import numpy as np
import pandas as pd
from scipy.linalg import expm

# (nhãn giao diện, giới hạn dưới, giới hạn trên, mặc định, bước nhập, diễn giải)
FIELDS = {
    "m": ("Khối lượng m (kg)", .05, 20., 1., .05, "Khối lượng vật gắn với lò xo. Ví dụ 500 g nhập 0.5."),
    "k": ("Độ cứng k (N/m)", .1, 200., 25., .1, "Lực đàn hồi trên mỗi mét biến dạng. k lớn làm vật dao động nhanh hơn."),
    "b": ("Hệ số cản b (N·s/m)", 0., 150., 1., .1, "Lực cản bằng −bv. Nhập 0 để bỏ lực cản."),
    "F0": ("Biên độ lực F₀ (N)", 0., 50., 1., .1, "Lực ngoài biến thiên theo F₀ cos(ωt). Nhập 0 để khảo sát dao động tự do."),
    "omega": ("Tần số góc cưỡng bức ω (rad/s)", 0., 80., 5., .1, "Nếu biết tần số f theo Hz, nhập ω = 2πf. Với ω = 0, lực ngoài là hằng số."),
    "x0": ("Li độ ban đầu x₀ (m)", -2., 2., .1, .01, "Đo từ vị trí cân bằng khi chưa tác dụng ngoại lực. Ví dụ 10 cm nhập 0.10."),
    "v0": ("Vận tốc ban đầu v₀ (m/s)", -10., 10., 0., .05, "Dấu dương chỉ chiều chuyển động sang phải. Thả vật từ nghỉ thì nhập 0."),
    "T": ("Thời gian khảo sát T (s)", 1., 60., 15., 1., "Khoảng thời gian ghi chuyển động. Tăng T để thấy rõ phần sau quá độ."),
}
DEFAULT = {key: field[3] for key, field in FIELDS.items()}


def characteristics(p):
    w0 = np.sqrt(p["k"] / p["m"])
    z = p["b"] / (2 * np.sqrt(p["k"] * p["m"]))
    if p["b"] == 0:
        regime = "Không cản"
    elif np.isclose(z, 1, rtol=1e-10, atol=0):
        regime = "Cản tới hạn"
    elif z < 1:
        regime = "Cản yếu"
    else:
        regime = "Quá cản"
    wr = w0 * np.sqrt(max(0, 1 - 2*z*z)) if z < 1/np.sqrt(2) and p["F0"] > 0 else np.nan
    return w0, z, 1/(2*z) if z else np.inf, wr, regime


def amplitude(p, omega):
    denom = np.hypot(p["k"] - p["m"] * omega**2, p["b"] * omega)
    if p["F0"] == 0:
        return np.zeros_like(omega, dtype=float)
    pole = (p["b"] == 0) & np.isclose(omega, np.sqrt(p["k"]/p["m"]), rtol=1e-13, atol=0)
    return np.divide(p["F0"], denom, out=np.full(np.shape(omega), np.inf), where=(denom > 0) & ~pole)


def resonance(p):
    w0, _, _, wr, _ = characteristics(p)
    grid = np.linspace(0, max(2.5*w0, 1.15*p["omega"]), 1001)
    w = np.unique(np.r_[grid, w0, p["omega"], wr if np.isfinite(wr) else w0])
    return pd.DataFrame({"omega_rad_s": w, "A_m": amplitude(p, w)})


def simulate(p):
    # Trạng thái [x, v, cos(ωt), sin(ωt)] cho phép dùng một ma trận bước cố định.
    m, k, b, force, w = (p[key] for key in ("m","k","b","F0","omega"))
    matrix = np.array([[0, 1, 0, 0], [-k/m, -b/m, force/m, 0],
                       [0, 0, 0, -w], [0, 0, w, 0]])
    rate = max(100, 32 * max(w, np.sqrt(k/m))/(2*np.pi))
    t = np.linspace(0, p["T"], int(np.ceil(rate*p["T"]))+1)
    step = expm(matrix * t[1])
    states = np.empty((len(t), 4))
    states[0] = [p["x0"], p["v0"], 1, 0]
    for i in range(1, len(t)):
        states[i] = step @ states[i-1]
    x, v = states[:, 0], states[:, 1]
    return pd.DataFrame({"t_s":t, "x_m":x, "v_m_s":v, "E_J":(k*x*x+m*v*v)/2})


def spectrum(p, d):
    # Parseval: tổng năng lượng các bin bằng cơ năng trung bình trên mẫu.
    n = len(d)
    X = np.fft.rfft(d.x_m) / n
    V = np.fft.rfft(d.v_m_s) / n
    e = (p["k"]*abs(X)**2 + p["m"]*abs(V)**2)/2
    e[1:(None if n % 2 else -1)] *= 2
    return pd.DataFrame({"f_Hz":np.fft.rfftfreq(n, d.t_s.iloc[1]), "E_bin_J":e})
