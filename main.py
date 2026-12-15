import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

def draw_dynamic_diamond(carat: float, cut: str, color: str, clarity: str):
    """4C 변수(Carat, Cut, Color, Clarity)에 따라 실시간으로 변하는 다이아몬드 렌더링"""
    fig, ax = plt.subplots(figsize=(6, 5.2), facecolor="#0F172A")
    ax.set_facecolor("#0F172A")

    # 1. Carat에 따른 물리적 직경 스케일 (실제 라운드 브릴리언트 직경 공식 근사)
    diameter_mm = 6.45 * (carat ** (1 / 3))
    scale = (carat ** (1 / 3)) / (1.0 ** (1 / 3))  # 1.0ct 기준 상대 배율 (0.58 ~ 1.71)
    r = min(1.35, max(0.45, 0.85 * scale))

    # 2. Cut 등급에 따른 프로포션(테이블 너비, 크라운 높이, 파빌리온 깊이, 광채 강도)
    cut_profiles = {
        "Fair":      {"table_r": 0.68, "crown_h": 0.18, "pav_d": 0.92, "sparkle": 0.15, "fire_cnt": 2},
        "Good":      {"table_r": 0.63, "crown_h": 0.21, "pav_d": 0.86, "sparkle": 0.35, "fire_cnt": 4},
        "Very Good": {"table_r": 0.59, "crown_h": 0.23, "pav_d": 0.82, "sparkle": 0.55, "fire_cnt": 6},
        "Premium":   {"table_r": 0.57, "crown_h": 0.24, "pav_d": 0.79, "sparkle": 0.78, "fire_cnt": 9},
        "Ideal":     {"table_r": 0.55, "crown_h": 0.25, "pav_d": 0.77, "sparkle": 1.00, "fire_cnt": 13},
    }
    cp = cut_profiles[cut]

    # 3. Color 등급에 따른 바디 틴트 (D: 무색 아이스블루 ~ J: 옅은 옐로우)
    color_palettes = {
        "D": ("#F8FAFC", "#E0F2FE", "#BAE6FD", "#7DD3FC"),
        "E": ("#F8FAFC", "#E2F1FC", "#C2E5FA", "#86D1F8"),
        "F": ("#F9FAFB", "#E5F0F8", "#CBE3F4", "#93CEF2"),
        "G": ("#FAFAF9", "#ECF0F1", "#D5E2EA", "#A5CBE2"),
        "H": ("#FCFBF7", "#F2EFE4", "#E2DEC9", "#C5BFA3"),
        "I": ("#FEFCE8", "#F7F1D0", "#EBE0AD", "#D4C382"),
        "J": ("#FEF9C3", "#F5E9B0", "#E8D589", "#CFB55B"),
    }
    c_top, c_light, c_mid, c_dark = color_palettes[color]

    # 주요 좌표 계산 (중심 y=0.15 기준)
    cy = 0.18
    girdle_h = 0.035 * r
    y_girdle_top = cy + girdle_h / 2
    y_girdle_bot = cy - girdle_h / 2
    y_table = y_girdle_top + cp["crown_h"] * r
    y_culet = y_girdle_bot - cp["pav_d"] * r
    tr = cp["table_r"] * r

    # 4. 다면체 패싯(Facet) 폴리곤 구성 (라운드 브릴리언트 측면 투시도)
    facets = [
        # 크라운 (상단부)
        ([(-tr, y_table), (tr, y_table), (tr * 0.55, y_girdle_top), (-tr * 0.55, y_girdle_top)], c_top),
        ([(-r, y_girdle_top), (-tr, y_table), (-tr * 0.55, y_girdle_top)], c_light),
        ([(tr, y_table), (r, y_girdle_top), (tr * 0.55, y_girdle_top)], c_mid),
        ([(-tr * 0.55, y_girdle_top), (0, y_table), (tr * 0.55, y_girdle_top)], "#FFFFFF"),
        # 거들 (중앙 테두리)
        ([(-r, y_girdle_top), (r, y_girdle_top), (r, y_girdle_bot), (-r, y_girdle_bot)], c_dark),
        # 파빌리온 (하단 원뿔부 5분할 면)
        ([(-r, y_girdle_bot), (-tr * 0.65, y_girdle_bot), (0, y_culet)], c_mid),
        ([(-tr * 0.65, y_girdle_bot), (-tr * 0.22, y_girdle_bot), (0, y_culet)], c_light),
        ([(-tr * 0.22, y_girdle_bot), (tr * 0.22, y_girdle_bot), (0, y_culet)], c_top),
        ([(tr * 0.22, y_girdle_bot), (tr * 0.65, y_girdle_bot), (0, y_culet)], c_mid),
        ([(tr * 0.65, y_girdle_bot), (r, y_girdle_bot), (0, y_culet)], c_dark),
    ]

    for coords, f_color in facets:
        poly = Polygon(coords, closed=True, facecolor=f_color, edgecolor="#94A3B8", linewidth=0.9, alpha=0.95)
        ax.add_patch(poly)

    # 5. Clarity 등급에 따른 내부 내포물(Inclusion) 렌더링
    clarity_inclusions = {
        "IF":   [],
        "VVS1": [(0.18, -0.15, 0.008, "dot")],
        "VVS2": [(-0.22, -0.12, 0.010, "dot"), (0.15, -0.28, 0.009, "dot")],
        "VS1":  [(-0.25, -0.10, 0.014, "dot"), (0.20, -0.22, 0.013, "dot"), (-0.05, -0.35, 0.012, "dot")],
        "VS2":  [(-0.30, -0.08, 0.018, "crystal"), (0.24, -0.18, 0.015, "dot"), (0.05, -0.32, 0.016, "dot"), (-0.12, -0.22, 0.012, "dot")],
        "SI1":  [(-0.32, -0.08, 0.024, "crystal"), (0.28, -0.15, 0.022, "crystal"), (-0.08, -0.28, 0.035, "feather"), (0.12, -0.40, 0.018, "dot")],
        "SI2":  [(-0.35, -0.06, 0.030, "crystal"), (0.30, -0.14, 0.028, "crystal"), (-0.12, -0.25, 0.055, "feather"), (0.18, -0.35, 0.045, "feather"), (0.0, -0.15, 0.022, "crystal")],
        "I1":   [(-0.38, -0.05, 0.042, "crystal"), (0.33, -0.12, 0.038, "crystal"), (-0.18, -0.22, 0.085, "feather"), (0.20, -0.30, 0.075, "feather"), (0.02, -0.18, 0.045, "crystal"), (-0.05, -0.45, 0.060, "feather"), (0.10, -0.08, 0.032, "crystal")],
    }

    for dx, dy, sz, kind in clarity_inclusions[clarity]:
        ix, iy = dx * r, cy + dy * r
        if kind == "dot":
            ax.add_patch(Circle((ix, iy), sz * r, color="#475569", alpha=0.65, zorder=5))
        elif kind == "crystal":
            ax.add_patch(Circle((ix, iy), sz * r, facecolor="#334155", edgecolor="#1E293B", linewidth=0.8, alpha=0.75, zorder=5))
        elif kind == "feather":
            ax.plot([ix - sz * r, ix + sz * r], [iy - sz * 0.5 * r, iy + sz * 0.5 * r], color="#475569", linewidth=1.3, alpha=0.75, zorder=5)
            ax.plot([ix - sz * 0.6 * r, ix + sz * 0.8 * r], [iy + sz * 0.4 * r, iy - sz * 0.3 * r], color="#64748B", linewidth=1.0, alpha=0.65, zorder=5)

    # 6. Cut 등급에 따른 빛 반사 스파클(Brilliance & Fire) 효과
    rng = np.random.default_rng(42)
    fire_colors = ["#FFFFFF", "#38BDF8", "#F472B6", "#FBBF24", "#A78BFA"]
    for i in range(cp["fire_cnt"]):
        sx = rng.uniform(-0.75 * r, 0.75 * r)
        sy = rng.uniform(y_culet + 0.25 * r, y_table - 0.02 * r)
        s_len = (0.05 + 0.07 * cp["sparkle"]) * r
        f_col = fire_colors[i % len(fire_colors)] if cp["sparkle"] > 0.5 else "#FFFFFF"
        ax.plot([sx - s_len, sx + s_len], [sy, sy], color=f_col, lw=1.4, alpha=0.85, zorder=6)
        ax.plot([sx, sx], [sy - s_len, sy + s_len], color=f_col, lw=1.4, alpha=0.85, zorder=6)
        ax.scatter([sx], [sy], s=25 * cp["sparkle"], color="#FFFFFF", alpha=0.9, zorder=7)

    # 7. 치수 보조선 및 스펙 라벨 표시
    dim_y = y_table + 0.14
    ax.plot([-r, r], [dim_y, dim_y], color="#38BDF8", lw=1.1, linestyle=":")
    ax.plot([-r, -r], [y_girdle_top + 0.03, dim_y + 0.03], color="#38BDF8", lw=1.0)
    ax.plot([r, r], [y_girdle_top + 0.03, dim_y + 0.03], color="#38BDF8", lw=1.0)
    ax.text(0, dim_y + 0.04, f"Est. Diameter: {diameter_mm:.2f} mm ({carat:.2f} ct)", color="#38BDF8", ha="center", fontsize=10, fontweight="bold")

    ax.text(
        0, -1.32,
        f"Cut: {cut} (Brilliance {int(cp['sparkle']*100)}%)  |  Color: {color}  |  Clarity: {clarity}",
        color="#E2E8F0", ha="center", fontsize=10, fontweight="bold"
    )

    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.45, 1.05)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout()
    return fig


# === TAB 4: 실시간 가격 예측 시뮬레이터 (다이아몬드 실시간 렌더링 포함) ===
with tab4:
    st.subheader("💎 실시간 다이아몬드 스펙 시뮬레이터 & 가격 예측")
    st.markdown("왼쪽에서 **4C 스펙**을 조정하면 오른쪽 다이아몬드의 **크기·비율·색감·내부 내포물·광채**와 **예측 가격**이 실시간으로 바뀝니다.")

    col_ctrl, col_gem = st.columns([1.05, 1.15])

    with col_ctrl:
        in_carat = st.slider("1️⃣ Carat (무게 - 크기 변화)", min_value=0.20, max_value=4.00, value=1.00, step=0.05)
        in_cut = st.select_slider(
            "2️⃣ Cut (세공 등급 - 비율 및 광채 변화)",
            options=["Fair", "Good", "Very Good", "Premium", "Ideal"],
            value="Ideal",
        )
        in_color = st.select_slider(
            "3️⃣ Color (색상 등급 - D 무색 ~ J 옐로우 틴트)",
            options=["J", "I", "H", "G", "F", "E", "D"],
            value="G",
        )
        in_clarity = st.select_slider(
            "4️⃣ Clarity (투명도 - 내부 내포물 변화)",
            options=["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"],
            value="VS2",
        )

        # 예측 가격 계산
        input_dict = {col: 0.0 for col in data["feature_cols"]}
        input_dict["log_carat"] = np.log(in_carat)
        if f"cut_{in_cut}" in input_dict:
            input_dict[f"cut_{in_cut}"] = 1.0
        if f"color_{in_color}" in input_dict:
            input_dict[f"color_{in_color}"] = 1.0
        if f"clarity_{in_clarity}" in input_dict:
            input_dict[f"clarity_{in_clarity}"] = 1.0

        X_input = pd.DataFrame([input_dict])[data["feature_cols"]]
        pred_log_val = data["lr_model"].predict(X_input)[0]
        pred_usd = np.exp(pred_log_val)

        rmse_log = m["test_rmse_log"]
        low_usd = np.exp(pred_log_val - rmse_log)
        high_usd = np.exp(pred_log_val + rmse_log)

        st.divider()
        m1, m2 = st.columns(2)
        m1.metric("예측 시장 가격 (USD)", f"${pred_usd:,.2f}", f"캐럿당 ${pred_usd / in_carat:,.0f}/ct")
        m2.metric("예상 적정 구간 (±1σ)", f"${low_usd:,.0f} ~ ${high_usd:,.0f}")

    with col_gem:
        gem_fig = draw_dynamic_diamond(in_carat, in_cut, in_color, in_clarity)
        st.pyplot(gem_fig, use_container_width=True)
        plt.close(gem_fig)















import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import statsmodels.api as sm
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from statsmodels.stats.outliers_influence import variance_inflation_factor

# ---------------------------------------------------------
# 1. 페이지 기본 설정
# ---------------------------------------------------------
st.set_page_config(
    page_title="다이아몬드 가격 예측 모델 분석 보고서",
    page_icon="💎",
    layout="wide",
)

# ---------------------------------------------------------
# 2. 데이터 로드 및 파이프라인 캐싱
# ---------------------------------------------------------
@st.cache_data
def run_analysis_pipeline():
    # 로컬 CSV 우선 탐색, 없을 경우 seaborn 내장 diamonds 데이터셋 사용
    if os.path.exists("diamonds.csv"):
        df_raw = pd.read_csv("diamonds.csv")
    else:
        df_raw = sns.load_dataset("diamonds")

    raw_count = len(df_raw)

    # 1단계: 중복 제거
    df_dedup = df_raw.drop_duplicates().reset_index(drop=True)
    dedup_removed = raw_count - len(df_dedup)

    # 2단계: 물리적 치수 이상치 제거 (0값 및 극단 오타)
    cond_zero = (df_dedup["x"] == 0) | (df_dedup["y"] == 0) | (df_dedup["z"] == 0)
    cond_extreme = (df_dedup["y"] > 20) | (df_dedup["z"] > 10)
    df_clean = df_dedup[~(cond_zero | cond_extreme)].reset_index(drop=True)
    outlier_removed = len(df_dedup) - len(df_clean)

    # VIF 비교 계산 (전체 9개 변수 vs 4C 4개 변수)
    cut_map = {"Fair": 1, "Good": 2, "Very Good": 3, "Premium": 4, "Ideal": 5}
    color_map = {"J": 1, "I": 2, "H": 3, "G": 4, "F": 5, "E": 6, "D": 7}
    clarity_map = {
        "I1": 1, "SI2": 2, "SI1": 3, "VS2": 4,
        "VS1": 5, "VVS2": 6, "VVS1": 7, "IF": 8
    }

    df_vif = df_clean.copy()
    df_vif["cut"] = df_vif["cut"].map(cut_map)
    df_vif["color"] = df_vif["color"].map(color_map)
    df_vif["clarity"] = df_vif["clarity"].map(clarity_map)

    X_all_cols = ["carat", "cut", "color", "clarity", "depth", "table", "x", "y", "z"]
    X_all_const = sm.add_constant(df_vif[X_all_cols])
    vif_all = [
        variance_inflation_factor(X_all_const.values, i + 1)
        for i in range(len(X_all_cols))
    ]

    X_4c_cols = ["carat", "cut", "color", "clarity"]
    X_4c_const = sm.add_constant(df_vif[X_4c_cols])
    vif_4c_vals = [
        variance_inflation_factor(X_4c_const.values, i + 1)
        for i in range(len(X_4c_cols))
    ]
    vif_4c_map = dict(zip(X_4c_cols, vif_4c_vals))

    vif_df = pd.DataFrame({
        "변수명": X_all_cols,
        "전체 변수(9개) VIF": [round(v, 2) for v in vif_all],
        "4C 변수(4개) VIF": [round(vif_4c_map[c], 2) if c in vif_4c_map else None for c in X_all_cols],
    })

    # 3단계: 4C 변수 선택 + Log-Log 변환 + 원-핫 인코딩
    df_prep = pd.DataFrame()
    df_prep["log_carat"] = np.log(df_clean["carat"])
    df_prep["log_price"] = np.log(df_clean["price"])

    cut_cats = ["Fair", "Good", "Very Good", "Premium", "Ideal"]
    color_cats = ["J", "I", "H", "G", "F", "E", "D"]
    clarity_cats = ["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"]

    df_cat = pd.DataFrame()
    df_cat["cut"] = pd.Categorical(df_clean["cut"], categories=cut_cats, ordered=True)
    df_cat["color"] = pd.Categorical(df_clean["color"], categories=color_cats, ordered=True)
    df_cat["clarity"] = pd.Categorical(df_clean["clarity"], categories=clarity_cats, ordered=True)

    ohe_df = pd.get_dummies(df_cat, drop_first=True, dtype=int)
    df_final = pd.concat([df_prep, ohe_df], axis=1)

    # 4단계: 층화 추출 8:2 분할 (log_price 10분위 기준)
    bins = pd.qcut(df_final["log_price"], q=10, labels=False)
    train_df, test_df = train_test_split(
        df_final, test_size=0.2, random_state=42, stratify=bins
    )

    X_train = train_df.drop(columns=["log_price"])
    y_train_log = train_df["log_price"]
    X_test = test_df.drop(columns=["log_price"])
    y_test_log = test_df["log_price"]

    # 5단계: 다중선형회귀(OLS) 학습
    lr_model = LinearRegression()
    lr_model.fit(X_train, y_train_log)

    X_train_sm = sm.add_constant(X_train)
    ols_model = sm.OLS(y_train_log, X_train_sm).fit()

    # 예측 및 성능 지표 산출
    pred_train_log = lr_model.predict(X_train)
    pred_train_price = np.exp(pred_train_log)
    actual_train_price = np.exp(y_train_log)

    pred_test_log = lr_model.predict(X_test)
    pred_test_price = np.exp(pred_test_log)
    actual_test_price = np.exp(y_test_log)

    metrics = {
        "train_r2_log": r2_score(y_train_log, pred_train_log),
        "train_rmse_log": np.sqrt(mean_squared_error(y_train_log, pred_train_log)),
        "train_r2_orig": r2_score(actual_train_price, pred_train_price),
        "train_rmse_orig": np.sqrt(mean_squared_error(actual_train_price, pred_train_price)),
        "train_mae_orig": mean_absolute_error(actual_train_price, pred_train_price),
        "train_mape": np.mean(np.abs((actual_train_price - pred_train_price) / actual_train_price)) * 100,
        "test_r2_log": r2_score(y_test_log, pred_test_log),
        "test_rmse_log": np.sqrt(mean_squared_error(y_test_log, pred_test_log)),
        "test_r2_orig": r2_score(actual_test_price, pred_test_price),
        "test_rmse_orig": np.sqrt(mean_squared_error(actual_test_price, pred_test_price)),
        "test_mae_orig": mean_absolute_error(actual_test_price, pred_test_price),
        "test_mape": np.mean(np.abs((actual_test_price - pred_test_price) / actual_test_price)) * 100,
    }

    # 회귀계수 요약 테이블
    coef_df = pd.DataFrame({
        "피처명": ols_model.params.index,
        "회귀계수(β)": ols_model.params.values,
        "표준오차": ols_model.bse.values,
        "t-통계량": ols_model.tvalues.values,
        "p-value": ols_model.pvalues.values,
        "가격 상승 배수(exp(β))": np.exp(ols_model.params.values),
    })

    # 테스트 세트 결과 데이터프레임
    test_eval_df = df_clean.loc[test_df.index, ["carat", "cut", "color", "clarity", "price"]].copy()
    test_eval_df["actual_log"] = y_test_log.values
    test_eval_df["pred_log"] = pred_test_log
    test_eval_df["residual_log"] = test_eval_df["actual_log"] - test_eval_df["pred_log"]
    test_eval_df["pred_price"] = pred_test_price
    test_eval_df["residual_price"] = test_eval_df["price"] - test_eval_df["pred_price"]
    test_eval_df["abs_err"] = np.abs(test_eval_df["residual_price"])
    test_eval_df["pct_err"] = (test_eval_df["abs_err"] / test_eval_df["price"]) * 100

    return {
        "raw_count": raw_count,
        "dedup_removed": dedup_removed,
        "outlier_removed": outlier_removed,
        "clean_count": len(df_clean),
        "train_count": len(train_df),
        "test_count": len(test_df),
        "vif_df": vif_df,
        "metrics": metrics,
        "coef_df": coef_df,
        "test_eval_df": test_eval_df,
        "lr_model": lr_model,
        "feature_cols": list(X_train.columns),
        "f_stat": ols_model.fvalue,
    }


data = run_analysis_pipeline()
m = data["metrics"]

# ---------------------------------------------------------
# 3. 사이드바 구성
# ---------------------------------------------------------
st.sidebar.title("💎 분석 파이프라인 요약")
st.sidebar.markdown("""
- **데이터셋:** Diamonds (53,940행)
- **정제 후:** 53,772행 (중복 146, 이상치 22 제거)
- **독립변수:** 4C (`carat`, `cut`, `color`, `clarity`)
- **전처리:** Log-Log 변환 + 원-핫 인코딩 (18 피처)
- **데이터 분할:** 층화 추출 8:2 (교차검증 미적용)
- **모델:** 다중선형회귀 (OLS)
""")
st.sidebar.divider()
st.sidebar.info("상단 탭을 이동하며 단계별 분석 근거, 회귀계수, 잔차 진단 및 실시간 가격 예측을 확인할 수 있습니다.")

# ---------------------------------------------------------
# 4. 메인 헤더 및 핵심 KPI
# ---------------------------------------------------------
st.title("💎 다이아몬드 가격 예측 모델링 분석 보고서")
st.caption("4C 변수 기반 Log-Log 다중선형회귀(OLS) 구축 및 테스트 세트(20%) 검증 결과")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("최종 정제 데이터", f"{data['clean_count']:,}행", f"-{data['dedup_removed'] + data['outlier_removed']}행 정제")
k2.metric("Test R² (로그 공간)", f"{m['test_r2_log']:.4f}", f"Train {m['train_r2_log']:.4f}")
k3.metric("Test R² (원본 달러)", f"{m['test_r2_orig']:.4f}", f"Train {m['train_r2_orig']:.4f}")
k4.metric("Test MAE ($)", f"${m['test_mae_orig']:.2f}", f"RMSE ${m['test_rmse_orig']:.2f}")
k5.metric("Test MAPE (%)", f"{m['test_mape']:.2f}%", "음수 예측 0건")

st.divider()

# ---------------------------------------------------------
# 5. 탭 기반 보고서 본문
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ 데이터 정제 및 변수 선택",
    "2️⃣ 회귀 모델 및 계수 해석",
    "3️⃣ 테스트 성능 및 잔차 진단",
    "4️⃣ 실시간 가격 예측 시뮬레이터",
])

# === TAB 1: 데이터 정제 및 변수 선택 ===
with tab1:
    st.subheader("1. 데이터 정제 파이프라인 (53,940행 → 53,772행)")
    c1, c2 = st.columns([1.1, 1])
    with c1:
        clean_summary = pd.DataFrame([
            {"단계": "원본 데이터", "처리 기준": "초기 로드", "제거 건수": 0, "잔여 행 수": data["raw_count"]},
            {"단계": "1차 정제", "처리 기준": "완전 중복 레코드 삭제", "제거 건수": data["dedup_removed"], "잔여 행 수": data["raw_count"] - data["dedup_removed"]},
            {"단계": "2차 정제", "처리 기준": "치수(x,y,z) 0값(19건) 및 극단 오타(3건) 일괄 삭제", "제거 건수": data["outlier_removed"], "잔여 행 수": data["clean_count"]},
            {"단계": "데이터 분할", "처리 기준": "log_price 10분위 층화 분할 (80:20)", "제거 건수": 0, "잔여 행 수": f"Train {data['train_count']:,} / Test {data['test_count']:,}"},
        ])
        st.dataframe(clean_summary, use_container_width=True, hide_index=True)

    with c2:
        st.markdown("""
        **핵심 전처리 의사결정 근거**
        - **이상치 일괄 삭제 채택:** 물리적으로 불가능한 0값(19건)과 소수점 오기입 극단치(`y=58.90`, `z=31.80` 등 3건)는 전체의 **0.04%**에 불과하므로 인위적 대체값 대신 일괄 삭제하여 추정 오차 유입을 차단했습니다.
        - **Log-Log 변환 적용:** 원본 `price`를 그대로 선형 회귀에 투입하면 소형 다이아몬드에서 음수(`$-`) 가격이 예측되며, `price`만 단독 로그 변환 시 대형 원석에서 예측가가 수백만 달러로 폭증합니다. 양변 로그 변환(`log_carat`, `log_price`)으로 멱함수(Power Law) 관계를 선형화했습니다.
        - **원-핫 인코딩 채택:** `Cut`, `Color`, `Clarity`는 보석학적으로 명확한 서열 속성이지만 등급 간 가격 상승 간격이 비균일(비등간격)하므로 최하위 등급(`Fair`, `J`, `I1`)을 기준으로 원-핫 인코딩을 적용했습니다.
        """)

    st.subheader("2. 4C 독립변수 선정 및 다중공선성(VIF) 해소")
    v1, v2 = st.columns([1, 1.2])
    with v1:
        st.dataframe(data["vif_df"], use_container_width=True, hide_index=True)
    with v2:
        st.markdown("""
        - **상관계수 상위 변수 추출의 함정:** 단순 피어슨 상관계수 상위 4개(`carat`, `x`, `y`, `z`)만 추출할 경우, 서로 상관계수가 0.98 이상인 크기 변수만 중복 선택되고 정작 품질 핵심 변수(`cut`, `color`, `clarity`)가 탈락하여 예측 오차(MAE)가 3배 이상 급증합니다.
        - **4C 핵심 변수(4개) 채택 효과:** 물리적 치수(`x, y, z`)와 비율(`depth, table`)을 제외하고 4C만 남기면 전체 9개 변수 대비 설명력 손실은 극히 미미하면서, `carat`의 VIF가 **25.11 → 1.28**로 낮아져 모든 변수의 VIF가 **1.04 ~ 1.28** 범위로 안정화됩니다.
        """)

# === TAB 2: 회귀 모델 및 계수 해석 ===
with tab2:
    st.subheader("1. 추정된 다중선형회귀(OLS) 회귀계수 및 가격 배수")
    st.markdown(f"훈련 데이터(**{data['train_count']:,}행**, 18개 피처) 학습 결과 $F$-통계량은 **{data['f_stat']:,.1f}** ($p < 0.0001$)이며, 모든 독립변수가 통계적으로 유의합니다.")

    coef_display = data["coef_df"].copy()
    coef_display["회귀계수(β)"] = coef_display["회귀계수(β)"].round(4)
    coef_display["표준오차"] = coef_display["표준오차"].round(4)
    coef_display["t-통계량"] = coef_display["t-통계량"].round(2)
    coef_display["p-value"] = coef_display["p-value"].apply(lambda x: "< 0.0001" if x < 0.0001 else f"{x:.4f}")
    coef_display["가격 상승 배수(exp(β))"] = coef_display["가격 상승 배수(exp(β))"].round(4)

    st.dataframe(coef_display, use_container_width=True, hide_index=True)

    st.subheader("2. 4C 등급별 가격 상승 배수 시각화 (기준 등급 = 1.00배)")
    coef_series = data["coef_df"].set_index("피처명")["가격 상승 배수(exp(β))"]

    c_cut, c_col, c_cla = st.columns(3)

    with c_cut:
        cut_df = pd.DataFrame({
            "등급": ["Fair (기준)", "Good", "Very Good", "Premium", "Ideal"],
            "배수": [1.0, coef_series["cut_Good"], coef_series["cut_Very Good"], coef_series["cut_Premium"], coef_series["cut_Ideal"]],
        })
        fig_cut = px.bar(cut_df, x="등급", y="배수", text=cut_df["배수"].apply(lambda x: f"{x:.2f}x"), title="Cut 등급별 가격 배수")
        fig_cut.update_traces(marker_color="#4C72B0", textposition="outside")
        fig_cut.update_yaxes(range=[0.8, 1.35])
        st.plotly_chart(fig_cut, use_container_width=True)

    with c_col:
        col_df = pd.DataFrame({
            "등급": ["J (기준)", "I", "H", "G", "F", "E", "D"],
            "배수": [1.0, coef_series["color_I"], coef_series["color_H"], coef_series["color_G"], coef_series["color_F"], coef_series["color_E"], coef_series["color_D"]],
        })
        fig_col = px.bar(col_df, x="등급", y="배수", text=col_df["배수"].apply(lambda x: f"{x:.2f}x"), title="Color 등급별 가격 배수")
        fig_col.update_traces(marker_color="#55A868", textposition="outside")
        fig_col.update_yaxes(range=[0.8, 1.9])
        st.plotly_chart(fig_col, use_container_width=True)

    with c_cla:
        cla_df = pd.DataFrame({
            "등급": ["I1 (기준)", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"],
            "배수": [
                1.0, coef_series["clarity_SI2"], coef_series["clarity_SI1"], coef_series["clarity_VS2"],
                coef_series["clarity_VS1"], coef_series["clarity_VVS2"], coef_series["clarity_VVS1"], coef_series["clarity_IF"]
            ],
        })
        fig_cla = px.bar(cla_df, x="등급", y="배수", text=cla_df["배수"].apply(lambda x: f"{x:.2f}x"), title="Clarity 등급별 가격 배수")
        fig_cla.update_traces(marker_color="#C44E52", textposition="outside")
        fig_cla.update_yaxes(range=[0.8, 3.4])
        st.plotly_chart(fig_cla, use_container_width=True)

# === TAB 3: 테스트 성능 및 잔차 진단 ===
with tab3:
    st.subheader("1. Train vs Test 성능 비교")
    comp_df = pd.DataFrame([
        {
            "데이터셋": f"Train ({data['train_count']:,}행)",
            "Log R²": round(m["train_r2_log"], 4),
            "Log RMSE": round(m["train_rmse_log"], 4),
            "원본 가격 R²": round(m["train_r2_orig"], 4),
            "RMSE ($)": round(m["train_rmse_orig"], 2),
            "MAE ($)": round(m["train_mae_orig"], 2),
            "MAPE (%)": round(m["train_mape"], 2),
        },
        {
            "데이터셋": f"Test ({data['test_count']:,}행)",
            "Log R²": round(m["test_r2_log"], 4),
            "Log RMSE": round(m["test_rmse_log"], 4),
            "원본 가격 R²": round(m["test_r2_orig"], 4),
            "RMSE ($)": round(m["test_rmse_orig"], 2),
            "MAE ($)": round(m["test_mae_orig"], 2),
            "MAPE (%)": round(m["test_mape"], 2),
        },
    ])
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    test_eval = data["test_eval_df"]
    sample_eval = test_eval.sample(n=min(3000, len(test_eval)), random_state=42)

    g1, g2 = st.columns(2)
    with g1:
        fig_scatter = px.scatter(
            sample_eval,
            x="price",
            y="pred_price",
            color="clarity",
            opacity=0.45,
            labels={"price": "실제 가격 ($)", "pred_price": "예측 가격 ($)", "clarity": "투명도"},
            title="실제 가격 vs 예측 가격 (Test 샘플 3,000건)",
        )
        fig_scatter.add_trace(
            go.Scatter(x=[0, 20000], y=[0, 20000], mode="lines", name="이상적 예측선 (y=x)", line=dict(color="red", dash="dash"))
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    with g2:
        fig_hist = px.histogram(
            test_eval,
            x="residual_log",
            nbins=60,
            labels={"residual_log": "로그 잔차 [Actual - Predicted log(price)]"},
            title=f"로그 잔차 분포 (평균: {test_eval['residual_log'].mean():.4f}, 표준편차: {test_eval['residual_log'].std():.4f})",
            color_discrete_sequence=["#FF7F0E"],
        )
        fig_hist.add_vline(x=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig_hist, use_container_width=True)

    st.subheader("2. 가격대별 예측 오차 분석 (Test Set 전체 10,755건)")
    test_eval["가격 구간"] = pd.cut(
        test_eval["price"],
        bins=[0, 1000, 3000, 6000, 10000, 20000],
        labels=["~$1,000", "$1,000~$3,000", "$3,000~$6,000", "$6,000~$10,000", "$10,000+"],
    )
    tier_table = (
        test_eval.groupby("가격 구간", observed=False)
        .agg(
            표본수=("price", "count"),
            평균실제가=("price", "mean"),
            평균예측가=("pred_price", "mean"),
            MAE=("abs_err", "mean"),
            RMSE=("abs_err", lambda x: np.sqrt(np.mean(x**2))),
            MAPE=("pct_err", "mean"),
        )
        .reset_index()
        .round(2)
    )
    st.dataframe(tier_table, use_container_width=True, hide_index=True)

    st.info("💡 **잔여 한계점:** 전체 가격대에서 상대 오차율(MAPE)은 9.1%~12.0%로 일정하지만, 3~4캐럿 이상의 대형 원석 중 최하위 투명도(`I1`) 조합에서는 상호작용 항 부재 및 데이터 상한선($18,823) 영향으로 과대 예측 오차가 발생합니다.")

# === TAB 4: 실시간 가격 예측 시뮬레이터 ===
with tab4:
    st.subheader("💎 신규 다이아몬드 스펙 기반 가격 예측 시뮬레이터")
    st.markdown("4C 스펙을 입력하면 학습된 Log-Log 다중선형회귀 모델이 적정 시장 가격($)을 즉시 산출합니다.")

    s1, s2, s3, s4 = st.columns(4)
    in_carat = s1.number_input("Carat (무게)", min_value=0.20, max_value=5.00, value=1.00, step=0.05)
    in_cut = s2.selectbox("Cut (세공 등급)", ["Fair", "Good", "Very Good", "Premium", "Ideal"], index=4)
    in_color = s3.selectbox("Color (색상 등급)", ["J", "I", "H", "G", "F", "E", "D"], index=3)
    in_clarity = s4.selectbox("Clarity (투명도 등급)", ["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"], index=3)

    # 입력 벡터 생성
    input_dict = {col: 0.0 for col in data["feature_cols"]}
    input_dict["log_carat"] = np.log(in_carat)

    if f"cut_{in_cut}" in input_dict:
        input_dict[f"cut_{in_cut}"] = 1.0
    if f"color_{in_color}" in input_dict:
        input_dict[f"color_{in_color}"] = 1.0
    if f"clarity_{in_clarity}" in input_dict:
        input_dict[f"clarity_{in_clarity}"] = 1.0

    X_input = pd.DataFrame([input_dict])[data["feature_cols"]]
    pred_log_val = data["lr_model"].predict(X_input)[0]
    pred_usd = np.exp(pred_log_val)

    # 로그 RMSE(0.1353) 기반 ±1 표준오차 구간
    rmse_log = m["test_rmse_log"]
    low_usd = np.exp(pred_log_val - rmse_log)
    high_usd = np.exp(pred_log_val + rmse_log)

    st.divider()
    r1, r2, r3 = st.columns(3)
    r1.metric("예측 가격 (USD)", f"${pred_usd:,.2f}")
    r2.metric("예상 적정 범위 (±1σ 로그 오차)", f"${low_usd:,.2f} ~ ${high_usd:,.2f}")
    r3.metric("캐럿당 단가 ($/ct)", f"${pred_usd / in_carat:,.2f}")
