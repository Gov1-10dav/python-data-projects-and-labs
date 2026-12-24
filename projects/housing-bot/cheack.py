import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats

df_housing = pd.read_csv('housing_data.csv')
def first_XI(df):
    df_housing=df.copy(True)
    df_housing['index_cat'] = df_housing['index'].apply(lambda x: 'Low' if x < 1.0 else 'High')
    contingency_table = pd.crosstab(df_housing['континент'], df_housing['index_cat'])
    chi2, p_val, dof, expected = stats.chi2_contingency(contingency_table)
    plt.figure(figsize=(10, 7))
    sns.heatmap(contingency_table, annot=True, fmt='d', cmap='YlGnBu')
    plt.title("Распределение уровней индекса по континентам", fontsize=15)
    plt.ylabel("Континент", fontsize=12)
    plt.xlabel("Категория индекса (Low < 1.0, High >= 1.0)", fontsize=12)
    plt.show()

def second_t(df):
    df_housing=df.copy(True)
    europe_percent = df_housing[df_housing['континент'] == 'Europe']['%']
    rest_of_world_percent = df_housing[df_housing['континент'] != 'Europe']['%']
    t_stat, p_val = stats.ttest_ind(europe_percent, rest_of_world_percent)
    df_housing['Region'] = df_housing['континент'].apply(lambda x: 'Europe' if x == 'Europe' else 'Rest of World')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df_housing, x='Region', y='%', palette='Set2')
    plt.title(f'Сравнение показателя %: Европа vs Остальной мир\n(t-test p-value ≈ 0.0078)', fontsize=14)
    plt.xlabel('Регион', fontsize=12)
    plt.ylabel('Показатель %', fontsize=12)
    plt.show()


def tri_ANOVA(df):
    df_housing=df.copy(True)
    groups = [group['ratio'].values for name, group in df_housing.groupby('континент')]
    f_stat, p_val = stats.f_oneway(*groups)
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df_housing, x='континент', y='ratio', palette='Set3')
    plt.title(f'Распределение доступности жилья (ratio) по континентам\n(ANOVA p-value ≈ {p_val:.4e})', fontsize=14)
    plt.xlabel('Континент', fontsize=12)
    plt.ylabel('Ratio (Доступность)', fontsize=12)
    plt.show()

def chetire_kor_analiz(df):
    df_housing=df.copy(True)
    r, p_val = stats.pearsonr(df_housing['%'], df_housing['index'])
    plt.figure(figsize=(10, 6))
    sns.regplot(data=df_housing, x='%', y='index', 
    scatter_kws={'alpha':0.5, 'color':'blue'}, 
    line_kws={'color':'red'})
    plt.title(f'Связь между % и index\n(r = {r:.2f}, p-value ≈ {p_val:.2e})', fontsize=14)
    plt.xlabel('Показатель % (Нагрузка/Затраты)', fontsize=12)
    plt.ylabel('Index (Доступность жилья)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.show()