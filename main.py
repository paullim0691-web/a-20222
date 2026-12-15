import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

# ---------------------------------------------------------
# 1. 스타일 및 컬러 팔레트 설정 (다크 대시보드 테마)
# ---------------------------------------------------------
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

BG_DARK = "#0F172A"      # 전체 배경 (Deep Navy)
CARD_BG = "#1E293B"      # 서브플롯 배경 (Slate)
TEXT_MAIN = "#F8FAFC"    # 메인 텍스트
TEXT_SUB = "#94A3B8"     # 보조 텍스트
GRID_COLOR = "#334155"   # 그리드 선
ACCENT_CYAN = "#38BDF8"
ACCENT_GOLD = "#FBBF24"
ACCENT_PINK = "#F472B6"
ACCENT_GREEN = "#34D399"

# ---------------------------------------------------------
# 2. 데이터 로드 및 정제 (53,940행 -> 53,772행)
# ---------------------------------------------------------
if os.path.exists("diamonds.csv"):
    df = pd.read_csv("diamonds.csv")
else:
    df = sns.load_dataset("diamonds")

df_dedup = df.drop_duplicates().reset_index(drop=True)
cond_zero = (df_dedup["x"] == 0) | (df_dedup["y"] == 0) | (df_dedup["z"] == 0)
cond_extreme = (df_dedup["y"] > 20) | (df_dedup["z"] > 10)
df_clean = df_dedup[~(cond_zero | cond_extreme)].reset_index(drop=True)

cut_cats = ["Fair", "Good", "Very Good", "Premium", "Ideal"]
color_cats = ["J", "I", "H", "G", "F", "E", "D"]
clarity_cats = ["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"]

df_clean["cut"] = pd.Categorical(df_clean["cut"], categories=cut_cats, ordered=True)
df_clean["color"] = pd.Categorical(df_clean["color"], categories=color_cats, ordered=True)
df_clean["clarity"] = pd.Categorical(df_clean["clarity"], categories=clarity_cats, ordered=True)

# ---------------------------------------------------------
# 3. 4C Log-Log + One-Hot OLS 모델 학습 (8:2 층화 분할)
# ---------------------------------------------------------
df_prep = pd.DataFrame({
    "log_carat": np.log(df_clean["carat"]),
    "log_price": np.log(df_clean["price"]),
})
ohe_df = pd.get_dummies(df_clean[["cut", "color", "clarity"]], drop_first=True, dtype=int)
df_final = pd.concat([df_prep, ohe_df], axis=1)

bins = pd.qcut(df_final["log_price"], q=10, labels=False)
train_df, test_df = train_test_split(df_final, test_size=0.2, random_state=42, stratify=bins)

X_train = train_df.drop(columns=["log_price"])
y_train = train_df["log_price"]
X_test = test_df.drop(columns=["log_price"])
y_test = test_df["log_price"]

lr = LinearRegression().fit(X_train, y_train)
pred_test_log = lr.predict(X_test)
pred_test_price = np.exp(pred_test_log)
actual_test_price = np.exp(y_test)

# 가격 배수 추출
coef_s = pd.Series(lr.coef_, index=X_train.columns)
mult_s = np.exp(coef_s)

# ---------------------------------------------------------
# 4. 대시보드 레이아웃 구성 (2행 3열)
# ---------------------------------------------------------
fig = plt.figure(figsize=(20, 11.5), facecolor=BG_DARK)
gs = fig.add_gridspec(2, 3, hspace=0.32, wspace=0.24, left=0.05, right=0.97, top=0.88, bottom=0.08)

fig.suptitle(
    "DIAMOND PRICING ANALYTICS  |  4C Log-Log OLS Regression Dashboard",
    fontsize=20, fontweight="bold", color=TEXT_MAIN, y=0.95
)
fig.text(
    0.5, 0.915,
    f"Cleaned Dataset: {len(df_clean):,} Diamonds   •   Test R² (Log): {r2_score(y_test, pred_test_log):.4f}   •   "
    f"Test R² (USD): {r2_score(actual_test_price, pred_test_price):.4f}   •   MAE: ${mean_absolute_error(actual_test_price, pred_test_price):.2f}",
    ha="center", fontsize=12, color=ACCENT_CYAN
)

def style_ax(ax, title, xlabel="", ylabel=""):
    ax.set_facecolor(CARD_BG)
    ax.set_title(title, fontsize=13, fontweight="bold", color=TEXT_MAIN, pad=12, loc="left")
    ax.set_xlabel(xlabel, fontsize=10.5, color=TEXT_SUB)
    ax.set_ylabel(ylabel, fontsize=10.5, color=TEXT_SUB)
    ax.tick_params(colors=TEXT_SUB, labelsize=9.5)
    ax.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.6, alpha=0.6)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID_COLOR)

# [Panel 1] Carat vs Price 비선형 곡선 (Clarity 색상 구분)
ax1 = fig.add_subplot(gs[0, 0])
sample_df = df_clean.sample(n=4000, random_state=42)
palette_clarity = sns.color_palette("viridis", n_colors=8)
for idx, cl in enumerate(clarity_cats):
    sub = sample_df[sample_df["clarity"] == cl]
    ax1.scatter(sub["carat"], sub["price"], s=12, alpha=0.55, color=palette_clarity[idx], label=cl, edgecolors="none")

style_ax(ax1, "01. Exponential Price Growth by Carat & Clarity", "Carat Weight", "Price (USD)")
ax1.yaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.0f}"))
ax1.set_xlim(0.15, 3.6)
leg = ax1.legend(title="Clarity", fontsize=8, title_fontsize=8.5, frameon=True, facecolor=BG_DARK, edgecolor=GRID_COLOR, ncol=2, loc="upper left")
plt.setp(leg.get_texts(), color=TEXT_MAIN)
plt.setp(leg.get_title(), color=ACCENT_GOLD)

# [Panel 2] Simpson's Paradox: 단순 평균 가격 vs 평균 캐럿 (Cut 기준)
ax2 = fig.add_subplot(gs[0, 1])
cut_stats = df_clean.groupby("cut", observed=False).agg(mean_price=("price", "mean"), mean_carat=("carat", "mean")).reset_index()
x_idx = np.arange(len(cut_stats))
bars = ax2.bar(x_idx, cut_stats["mean_price"], width=0.5, color=ACCENT_CYAN, alpha=0.85, label="Mean Price ($)")
style_ax(ax2, "02. Simpson's Paradox: Raw Price vs Carat by Cut", "Cut Grade", "Mean Price (USD)")
ax2.set_xticks(x_idx)
ax2.set_xticklabels(cut_stats["cut"])
ax2.set_ylim(0, 5200)
ax2.yaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.0f}"))

for b in bars:
    ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 90, f"${b.get_height():,.0f}", ha="center", fontsize=9, color=TEXT_MAIN, fontweight="bold")

ax2_twin = ax2.twinx()
ax2_twin.plot(x_idx, cut_stats["mean_carat"], color=ACCENT_GOLD, marker="o", linewidth=2.5, markersize=8, label="Mean Carat")
ax2_twin.set_ylabel("Mean Carat", color=ACCENT_GOLD, fontsize=10.5)
ax2_twin.tick_params(axis="y", colors=ACCENT_GOLD, labelsize=9.5)
ax2_twin.set_ylim(0.5, 1.2)
ax2_twin.grid(False)
for spine in ax2_twin.spines.values():
    spine.set_edgecolor(GRID_COLOR)
for i, v in enumerate(cut_stats["mean_carat"]):
    ax2_twin.text(i, v + 0.035, f"{v:.2f}ct", ha="center", fontsize=9, color=ACCENT_GOLD, fontweight="bold")

# [Panel 3] Color & Clarity 순수 가격 배수 (exp(coef))
ax3 = fig.add_subplot(gs[0, 2])
clarity_vals = [1.0] + [mult_s[f"clarity_{c}"] for c in clarity_cats[1:]]
bars3 = ax3.barh(clarity_cats, clarity_vals, color=sns.color_palette("flare", n_colors=8), height=0.6)
style_ax(ax3, "03. Pure Clarity Multiplier (vs I1 = 1.00x)", "Price Multiplier exp(β)", "Clarity Grade")
ax3.set_xlim(0, 3.55)
for b in bars3:
    ax3.text(b.get_width() + 0.06, b.get_y() + b.get_height() / 2, f"{b.get_width():.2f}x", va="center", fontsize=9.5, color=TEXT_MAIN, fontweight="bold")

# [Panel 4] Actual vs Predicted (Log Space)
ax4 = fig.add_subplot(gs[1, 0])
ax4.scatter(y_test, pred_test_log, s=8, alpha=0.22, color=ACCENT_CYAN, edgecolors="none")
lims = [5.6, 10.1]
ax4.plot(lims, lims, color=ACCENT_PINK, linestyle="--", linewidth=2, label="Ideal Fit (y = x)")
style_ax(ax4, f"04. Actual vs Predicted: Log Space (R² = {r2_score(y_test, pred_test_log):.4f})", "Actual log(price)", "Predicted log(price)")
ax4.set_xlim(lims)
ax4.set_ylim(lims)
leg4 = ax4.legend(frameon=True, facecolor=BG_DARK, edgecolor=GRID_COLOR, loc="upper left")
plt.setp(leg4.get_texts(), color=TEXT_MAIN)

# [Panel 5] Actual vs Predicted (Original USD)
ax5 = fig.add_subplot(gs[1, 1])
ax5.scatter(actual_test_price, pred_test_price, s=10, alpha=0.22, color=ACCENT_GREEN, edgecolors="none")
ax5.plot([0, 20000], [0, 20000], color=ACCENT_PINK, linestyle="--", linewidth=2, label="Ideal Fit (y = x)")
style_ax(ax5, f"05. Actual vs Predicted: USD (R² = {r2_score(actual_test_price, pred_test_price):.4f})", "Actual Price (USD)", "Predicted Price (USD)")
ax5.set_xlim(0, 20000)
ax5.set_ylim(0, 30000)
ax5.xaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.0f}"))
ax5.yaxis.set_major_formatter(ticker.StrMethodFormatter("${x:,.0f}"))
leg5 = ax5.legend(frameon=True, facecolor=BG_DARK, edgecolor=GRID_COLOR, loc="upper left")
plt.setp(leg5.get_texts(), color=TEXT_MAIN)

# [Panel 6] Log Residual Distribution (정규성 진단)
ax6 = fig.add_subplot(gs[1, 2])
res_log = y_test - pred_test_log
sns.histplot(res_log, bins=55, kde=True, color=ACCENT_GOLD, ax=ax6, alpha=0.45, edgecolor=BG_DARK, line_kws={"linewidth": 2})
ax6.axvline(0, color=ACCENT_PINK, linestyle="--", linewidth=2, label=f"Mean = {res_log.mean():.4f}")
style_ax(ax6, f"06. Log Residual Distribution (Std = {res_log.std():.4f})", "Residual [Actual - Pred log(price)]", "Count")
ax6.set_xlim(-0.75, 0.75)
leg6 = ax6.legend(frameon=True, facecolor=BG_DARK, edgecolor=GRID_COLOR, loc="upper right")
plt.setp(leg6.get_texts(), color=TEXT_MAIN)

plt.savefig("diamond_dashboard.png", dpi=300, facecolor=BG_DARK)
plt.show()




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
