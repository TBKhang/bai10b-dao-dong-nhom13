from pathlib import Path
import json
import base64
import plotly.graph_objects as pg
from zipfile import BadZipFile
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from model import FIELDS, DEFAULT, amplitude, characteristics, resonance, simulate, spectrum

ROOT = Path(__file__).parent
st.set_page_config(page_title="Nhóm 13 · Bài 10B · Phòng thí nghiệm vật lý", page_icon="〰️", layout="wide")
s = st.session_state
s.setdefault("page", 0)
s.setdefault("params", DEFAULT.copy())
s.setdefault("history", [])
s.setdefault("completed", set())
s.setdefault("entered_results", DEFAULT.copy())
st.markdown("""<style>
.block-container{max-width:1240px;padding-top:3.2rem}
[data-testid=stSidebar]{background:#122f49}
[data-testid=stSidebar] h2,[data-testid=stSidebar] p{color:#ecf7fc}
[data-testid=stSidebar] button{background:#21415c;border:1px solid #466178}
[data-testid=stSidebar] button[kind=primary]{background:#166d72}
.hero{background:linear-gradient(110deg,#10314b,#125a70);padding:clamp(22px,4vw,54px);border-radius:20px;color:#fff;margin:12px 0 24px}
.hero h1{color:white;max-width:800px;letter-spacing:-.035em;font-size:clamp(32px,4vw,56px);line-height:1.12}
.hero p{color:#deedf3;max-width:650px;font-size:18px}.eyebrow{font-weight:700;letter-spacing:.12em;font-size:12px;color:#a7e4de}
[data-testid=stMetric]{background:white;border:1px solid #d8e4ea;border-radius:14px;padding:13px}
[data-testid=stSidebar]{background:linear-gradient(155deg,#102c43,#174656)}
[data-testid=stSidebar] button:hover{border-color:#68cfbe}
[data-testid=stVerticalBlockBorderWrapper]{background:#fff;border-radius:16px}
.hero{min-height:245px;background-color:#102e41;background-size:cover;background-position:center;display:flex;flex-direction:column;justify-content:center}
.hero h1{max-width:640px}.hero p{max-width:48ch;line-height:1.5}
@media(max-width:720px){.hero{min-height:230px}.hero p{max-width:28ch}}
</style>""", unsafe_allow_html=True)


def go(page):
    if page == s.page:
        return
    s.history.append(s.page)
    if s.page == 0 and page in (1, 2):
        s.completed.add(0)
    if s.page == 1 and page == 2:
        s.completed.add(1)
    if page == 2:
        s.entered_results = s.params.copy()
        s.completed.add(2)
    s.page = page


def back():
    s.page = s.history.pop()
    if s.page == 2:
        s.entered_results = s.params.copy()



def nav(label, page, **kwargs):
    st.button(label, on_click=go, args=(page,), use_container_width=True, **kwargs)


with st.sidebar:
    st.header("Phòng thí nghiệm vật lý")
    st.write("Nhóm 13 · Tin học Vật lý Kỹ thuật")
    st.divider()
    for i, title in enumerate(["01 · Giới thiệu", "02 · Nhập số liệu", "03 · Kết quả", "Phân tích từ tệp"]):
        if i == 3:
            st.progress(len(s.completed)/3, text=f"Đã hoàn thành {len(s.completed)}/3 giai đoạn")
            st.divider()
            st.write("**Công cụ dữ liệu**")
        nav(title, i, type="primary" if s.page == i else "secondary")

st.caption("NHÓM 13   /   PHÒNG THÍ NGHIỆM VẬT LÝ   /   BÀI 10B")
if s.history:
    st.button("← Quay lại trang trước", on_click=back)



def controls(prefix):
    cols = st.columns(2)
    for i,(key, (label, low, high, default, step, hint)) in enumerate(FIELDS.items()):
        with cols[i%2]:
            s.params[key] = st.number_input(label, low, high, float(s.params[key]), step,
                                            format="%.4f", key=prefix+key, help=f"**{label}**  ·  {hint} Khoảng nhập từ {low:g} đến {high:g}.")


def chart(df, x, y, xlabel, ylabel, *, group=None, order=None, points=False):
    data = df.replace([np.inf, -np.inf], np.nan)
    fig = pg.Figure()
    groups = data.groupby(group, sort=False) if group else [(None, data)]
    for i, (name, series) in enumerate(groups):
        if order:
            series = series.sort_values(order)
        color = ["#087b80", "#c56727"][i % 2]
        fig.add_scatter(x=series[x], y=series[y], name=name,
                        mode="markers" if points else "lines", showlegend=bool(group),
                        marker=dict(color=color, size=6), line=dict(color=color, width=2),
                        hovertemplate=f"{xlabel}: %{{x:.5g}}<br>{ylabel}: %{{y:.5g}}<extra></extra>")
    fig.update_layout(
        height=340, margin=dict(l=12,r=14,t=52,b=12),
        xaxis_title=xlabel, yaxis_title=ylabel, plot_bgcolor="#f4f8fa",
        paper_bgcolor="white", font=dict(color="#163747"), dragmode="pan",
        legend=dict(orientation="h", y=-.23),
        updatemenus=[dict(type="buttons", direction="right", showactive=False,
                          x=0, y=1.04, xanchor="left", yanchor="bottom",
                          bgcolor="#e7f4f1", bordercolor="#a4c8c4", font=dict(size=12),
                          buttons=[dict(label="↺ Khôi phục đồ thị", method="relayout",
                                        args=[{"xaxis.autorange":True,"yaxis.autorange":True}])])])
    fig.update_xaxes(gridcolor="#dce7eb", automargin=True)
    fig.update_yaxes(gridcolor="#dce7eb", automargin=True)
    st.plotly_chart(fig, use_container_width=True, theme=None,
                    config={"locale":"vi","scrollZoom":True,"doubleClick":"reset+autosize",
                            "displaylogo":False,"modeBarButtonsToRemove":["select2d","lasso2d"]})


def csv_button(title, df, filename):
    st.download_button(title, df.to_csv(index=False).encode("utf-8-sig"), filename, "text/csv")


def stats(p):
    w0,z,q,wr,reg = characteristics(p)
    for col, title, val in zip(st.columns(4), ["Tần số riêng f₀","Hệ số phẩm chất Q","Cộng hưởng ωᵣ","Tỉ số cản ζ"],
            [f"{w0/(2*np.pi):.3f} Hz", f"{q:.3f}" if np.isfinite(q) else "∞",
             f"{wr:.3f} rad/s" if np.isfinite(wr) else "—", f"{z:.3f}"]):
        col.metric(title,val)
    st.write(f"**{reg}** · ω₀ = {w0:.4g} rad/s · b tới hạn = {2*np.sqrt(p['m']*p['k']):.4g} N·s/m.")
    if p["F0"] == 0:
        st.info("Lực ngoài bằng 0. Hệ chuyển động theo điều kiện đầu. Biên độ đáp ứng cưỡng bức bằng 0.")
    elif not np.isfinite(wr):
        st.info("Biên độ lớn nhất ở ω = 0. Hệ không có đỉnh cộng hưởng li độ ở tần số dương.")
    elif p["b"] == 0:
        st.info("Ở ω = ω₀, ngoại lực làm biên độ tăng theo thời gian. Biên độ cộng hưởng lý tưởng là vô hạn.")
    else:
        st.caption(f"Đỉnh cộng hưởng li độ tại fᵣ = {wr/(2*np.pi):.4f} Hz, biên độ xác lập {amplitude(p,wr):.4g} m.")


def results(p, tag):
    stats(p)
    d = simulate(p)
    st.subheader("Chuyển động của hệ lò xo – vật")
    template = (ROOT/"animation.html").read_text(encoding="utf8")
    payload = json.dumps({"x":d.x_m.round(10).tolist(), "T":p["T"]})
    components.html(template.replace("__DATA__",payload), height=275)
    left,right = st.columns(2)
    with left:
        st.subheader("Li độ theo thời gian")
        chart(d,"t_s","x_m","Thời gian t (s)","Li độ x (m)")
    with right:
        st.subheader("Giản đồ pha")
        chart(d,"x_m","v_m_s","Li độ x (m)","Vận tốc v (m/s)",order="t_s")
    st.caption("Giản đồ pha nối các điểm (x, v) theo thời gian. Với cản yếu, quỹ đạo tự do co dần khi cơ năng tiêu hao.")
    curve = resonance(p)
    st.subheader("Đường cộng hưởng")
    chart(curve,"omega_rad_s","A_m","Tần số góc kích thích ω (rad/s)","Biên độ cưỡng bức A (m)")
    a = float(amplitude(p, p["omega"]))
    st.caption(f"Ở ω đang chọn = {p['omega']:g} rad/s, biên độ đáp ứng điều hòa A = {a:.5g} m. Khi b = 0, đồ thị bỏ điểm vô hạn.")
    with st.expander("Cơ năng và phổ năng lượng", expanded=True):
        left,right = st.columns(2)
        with left:
            chart(d,"t_s","E_J","Thời gian t (s)","Cơ năng E (J)")
        with right:
            sp = spectrum(p,d)
            chart(sp,"f_Hz","E_bin_J","Tần số f (Hz)","Năng lượng mỗi bin (J)",points=True)
        st.caption("Phổ FFT một phía phân rã li độ và vận tốc theo tần số. Tổng các bin bằng cơ năng trung bình trên khoảng khảo sát. Kéo để dịch đồ thị, cuộn để phóng to.")
    left,right = st.columns(2)
    with left:
        csv_button("↓ Tải chuỗi thời gian (CSV)",d,f"{tag}_chuyen_dong.csv")
    with right:
        csv_button("↓ Tải đường cộng hưởng (CSV)",curve,f"{tag}_cong_huong.csv")


def preset(b):
    s.params = dict(DEFAULT,b=b)
    for key,value in s.params.items():
        s["in_"+key] = value


def restore_model():
    s.params = s.entered_results.copy()
    for key, value in s.params.items():
        s["live_"+key] = value


if s.page == 0:
    photo = base64.b64encode((ROOT/"lab-spring.webp").read_bytes()).decode("ascii")
    st.markdown(f"""<div class="hero" style="background-image:linear-gradient(90deg,rgba(10,35,52,.98) 12%,rgba(10,35,52,.88) 46%,rgba(10,35,52,.1) 80%),url(data:image/webp;base64,{photo});background-position:center,right center;background-size:cover,auto 110%;background-repeat:no-repeat">
    <div class="eyebrow">NHÓM 13 · BÀI THỰC HÀNH 10B</div><h1>Dao động tắt dần<br>và cộng hưởng</h1>
    <p>Khảo sát chuyển động của hệ lò xo – vật khi thay đổi lực cản và tần số kích thích.</p></div>""", unsafe_allow_html=True)
    for col,title,body in zip(st.columns(3),["Mục tiêu","Phương pháp","Đối tượng"],
            ["Nhận diện ba chế độ cản và tìm đỉnh trên đường biên độ – tần số.",
             "Tính chuyển động bằng ma trận chuyển trạng thái, đối chiếu với đáp ứng điều hòa lý thuyết.",
             "Sinh viên học cơ học, người làm thí nghiệm cần đối chiếu số đo với mô hình."]):
        with col.container(border=True):
            st.markdown("#### "+title)
            st.write(body)
    st.subheader("Cơ sở lý thuyết")
    st.latex(r"m\ddot x+b\dot x+kx=F_0\cos(\omega t)")
    st.write("Chọn chiều dương sang phải, gốc tại vị trí cân bằng của lò xo ngang khi chưa tác dụng ngoại lực. Giả thiết lò xo tuyến tính và lực cản tỉ lệ với vận tốc. Li độ thực tế gồm đáp ứng tự do và đáp ứng do ngoại lực.")
    st.latex(r"\omega_0=\sqrt{k/m},\quad \zeta=\frac{b}{2\sqrt{mk}},\quad Q=\frac{1}{2\zeta}")
    st.write("Khi 0 < ζ < 1, chuyển động tự do dao động tắt dần. Khi ζ = 1, hệ đạt cản tới hạn. Khi ζ > 1, hệ quá cản. Hai chế độ sau có đáp ứng tự do không tuần hoàn.")
    st.latex(r"A(\omega)=\frac{F_0}{\sqrt{(k-m\omega^2)^2+(b\omega)^2}},\qquad \omega_r=\omega_0\sqrt{1-2\zeta^2}")
    st.caption("Đỉnh cộng hưởng li độ ở tần số dương xuất hiện khi F₀ > 0 và ζ < 1/√2. Với b = 0, đỉnh là điểm kỳ dị của mô hình lý tưởng.")
    nav("Tiếp theo · Nhập số liệu →",1,type="primary")
elif s.page == 1:
    st.title("Thiết lập mô phỏng")
    st.caption("Di chuột lên biểu tượng tròn cạnh mỗi ô để xem tên đại lượng, đơn vị, ý nghĩa và khoảng nhập.")
    st.write("Chọn một bộ mẫu hoặc gõ số theo đơn vị ghi bên cạnh từng ô. Nhấn Enter sau khi gõ.")
    for col,label,b in zip(st.columns(3),["Cản yếu","Cản tới hạn","Quá cản"],[1.,10.,15.]):
        col.button(label,on_click=preset,args=(b,),use_container_width=True)
    controls("in_")
    nav("Tính toán và xem kết quả →",2,type="primary")
elif s.page == 2:
    st.title("Kết quả và phân tích")
    with st.expander("Điều chỉnh tham số ngay trên đồ thị"):
        controls("live_")
        st.button("↺ Khôi phục bộ tham số lúc mở kết quả", on_click=restore_model)
    results(s.params,"10B")
else:
    st.title("Phân tích từ tệp")
    st.write("Tải dữ liệu CSV hoặc Excel (.xlsx). Với Excel, chương trình đọc trang tính đầu tiên. CSV dùng dấu phẩy hoặc chấm phẩy ngăn cột và dấu chấm thập phân.")
    mode = st.radio("Loại dữ liệu",["Bộ tham số mô phỏng","Li độ thực nghiệm","Biên độ thực nghiệm"],horizontal=True)
    name = {"Bộ tham số mô phỏng":"tham_so","Li độ thực nghiệm":"li_do","Biên độ thực nghiệm":"bien_do"}[mode]
    sample = ROOT/"du_lieu_mau"/(name+".csv")
    st.download_button("↓ Tải tệp mẫu "+name,sample.read_bytes(),sample.name,"text/csv")
    st.caption({"tham_so":"Mỗi dòng là một hệ. Bắt buộc m, k, b, F0, omega. Có thể thêm x0, v0, T. Nếu thiếu cột tùy chọn, dùng x0 = 0.1 m, v0 = 0 m/s và T = 15 s.",
                "li_do":"Hai cột t_s (s) và x_m (m). Thời gian tính từ lúc bắt đầu mô phỏng, trong khoảng 0 đến T.",
                "bien_do":"Hai cột omega_rad_s (rad/s) và A_m (m). Mỗi dòng là biên độ xác lập đo ở một tần số góc."}[name])
    item = st.file_uploader("Chọn tệp dữ liệu",type=["csv","xlsx"],key=name)
    if item is not None:
        try:
            df = pd.read_excel(item) if item.name.lower().endswith(".xlsx") else pd.read_csv(item,sep=None,engine="python",encoding="utf-8-sig")
            df.columns = df.columns.astype(str).str.strip()
            if df.empty:
                raise ValueError("Tệp chưa có dòng dữ liệu.")
            required = {"tham_so":["m","k","b","F0","omega"],"li_do":["t_s","x_m"],"bien_do":["omega_rad_s","A_m"]}[name]
            missing = set(required)-set(df)
            if missing:
                raise ValueError("Thiếu cột "+", ".join(sorted(missing)))
            if name == "tham_so":
                cases = []
                for row,values in df.iterrows():
                    p = DEFAULT.copy()
                    for key,(_,lo,hi,*_) in FIELDS.items():
                        if key in df:
                            val = pd.to_numeric(values[key],errors="coerce")
                            if not lo <= val <= hi:
                                raise ValueError(f"Dòng {row+2}, cột {key} cần số từ {lo} đến {hi}.")
                            p[key] = float(val)
                    w,z,q,wr,reg = characteristics(p)
                    cases.append(dict(**p,f0_Hz=w/(2*np.pi),Q=q,zeta=z,omega_r_rad_s=wr,che_do=reg))
                summary = pd.DataFrame(cases)
                st.dataframe(summary,hide_index=True)
                csv_button("↓ Tải bảng so sánh", summary,"so_sanh_tham_so.csv")
                row = st.selectbox("Xem mô phỏng của dòng dữ liệu",range(len(cases)),format_func=lambda i:f"Trường hợp {i+1}")
                results(cases[row],f"he_{row+1}")
            else:
                with st.expander("Tham số mô hình dùng để đối chiếu",expanded=True):
                    controls("ref_"+name)
                x,y = required
                d = df[required].apply(pd.to_numeric,errors="coerce").sort_values(x).reset_index(drop=True)
                if not np.isfinite(d).all().all() or (d[x]<0).any():
                    raise ValueError("Dữ liệu phải là số hữu hạn và trục ngang phải ≥ 0.")
                if name=="li_do":
                    if d[x].max()>s.params["T"]:
                        raise ValueError("Thời điểm đo vượt T. Tăng thời gian khảo sát trong phần tham số phía trên.")
                    sim = simulate(s.params)
                    pred = np.interp(d[x],sim.t_s,sim.x_m)
                else:
                    if (d[y]<0).any():
                        raise ValueError("Biên độ cần ≥ 0.")
                    pred = amplitude(s.params,d[x].to_numpy())
                if not np.isfinite(pred).all():
                    raise ValueError("Có điểm trùng cộng hưởng lý tưởng b = 0. Chọn hệ số cản theo thực nghiệm để đối chiếu biên độ hữu hạn.")
                d["mo_hinh_m"] = pred
                d["sai_lech_m"] = d[y]-pred
                st.metric("Sai số bình phương trung bình lấy căn (RMSE)",f"{np.sqrt(np.mean(d.sai_lech_m**2)):.5g} m")
                plot = d.rename(columns={y:"Thực nghiệm","mo_hinh_m":"Mô hình"}).melt(id_vars=x,value_vars=["Thực nghiệm","Mô hình"],var_name="Nguồn",value_name="Giá trị")
                chart(plot,x,"Giá trị","Thời gian (s)" if name=="li_do" else "Tần số góc (rad/s)","Li độ (m)" if name=="li_do" else "Biên độ (m)",group="Nguồn",points=True)
                st.dataframe(d,hide_index=True)
                csv_button("↓ Tải số đo, dự đoán và sai lệch",d,"doi_chieu.csv")
        except (ValueError,UnicodeError,OSError,KeyError,BadZipFile) as exc:
            st.error(f"Chưa đọc được dữ liệu. {exc}")
