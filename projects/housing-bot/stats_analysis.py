import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use('Agg') # КРИТИЧЕСКИ ВАЖНО: Рисуем графики без графического интерфейса
import matplotlib.pyplot as plt
from scipy import stats
import logging

# Подключаемся к нашему логгеру
logger = logging.getLogger('housing_bot')

def first_XI(df):
    logger.debug("Выполняется Хи-квадрат тест...")
    df_housing = df.copy(deep=True)
    df_housing['index_cat'] = df_housing['index'].apply(lambda x: 'Low' if x < 1.0 else 'High')
    contingency_table = pd.crosstab(df_housing['континент'], df_housing['index_cat'])
    chi2, p_val, dof, expected = stats.chi2_contingency(contingency_table)
    
    plt.figure(figsize=(10, 7))
    sns.heatmap(contingency_table, annot=True, fmt='d', cmap='YlGnBu')
    plt.title("Распределение уровней индекса по континентам", fontsize=15)
    plt.ylabel("Континент", fontsize=12)
    plt.xlabel("Категория индекса (Low < 1.0, High >= 1.0)", fontsize=12)
    
    img_path = 'stat_chi2.png'
    plt.savefig(img_path, bbox_inches='tight')
    plt.close()
    
    conclusion = "Связь значима" if p_val < 0.05 else "Связь не значима"
    return f"Хи-квадрат: p-value = {p_val:.4f} ➡️ {conclusion}", img_path

def second_t(df):
    logger.debug("Выполняется t-test (Европа vs Остальной мир)...")
    df_housing = df.copy(deep=True)
    europe_percent = df_housing[df_housing['континент'] == 'Europe']['%']
    rest_of_world_percent = df_housing[df_housing['континент'] != 'Europe']['%']
    t_stat, p_val = stats.ttest_ind(europe_percent, rest_of_world_percent, equal_var=False)
    
    df_housing['Region'] = df_housing['континент'].apply(lambda x: 'Europe' if x == 'Europe' else 'Rest of World')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df_housing, x='Region', y='%', palette='Set2')
    plt.title(f'Сравнение показателя %: Европа vs Остальной мир\n(t-test p-value ≈ {p_val:.4f})', fontsize=14)
    plt.xlabel('Регион', fontsize=12)
    plt.ylabel('Показатель %', fontsize=12)
    
    img_path = 'stat_ttest.png'
    plt.savefig(img_path, bbox_inches='tight')
    plt.close()
    
    conclusion = "Различия значимы" if p_val < 0.05 else "Различия не значимы"
    return f"t-test (% Европа/Мир): p-value = {p_val:.4f} ➡️ {conclusion}", img_path

def tri_ANOVA(df):
    logger.debug("Выполняется ANOVA тест...")
    df_housing = df.copy(deep=True)
    groups = [group['ratio'].values for name, group in df_housing.groupby('континент')]
    f_stat, p_val = stats.f_oneway(*groups)
    
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df_housing, x='континент', y='ratio', palette='Set3')
    plt.title(f'Распределение доступности жилья (ratio) по континентам\n(ANOVA p-value ≈ {p_val:.4e})', fontsize=14)
    plt.xlabel('Континент', fontsize=12)
    plt.ylabel('Ratio (Доступность)', fontsize=12)
    
    img_path = 'stat_anova.png'
    plt.savefig(img_path, bbox_inches='tight')
    plt.close()
    
    conclusion = "Различия значимы" if p_val < 0.05 else "Различия не значимы"
    return f"ANOVA (ratio): p-value = {p_val:.4e} ➡️ {conclusion}", img_path

def chetire_kor_analiz(df):
    logger.debug("Выполняется Корреляционный анализ...")
    df_housing = df.copy(deep=True)
    r, p_val = stats.pearsonr(df_housing['%'], df_housing['index'])
    
    plt.figure(figsize=(10, 6))
    sns.regplot(data=df_housing, x='%', y='index', 
                scatter_kws={'alpha':0.5, 'color':'blue'}, 
                line_kws={'color':'red'})
    plt.title(f'Связь между % и index\n(r = {r:.2f}, p-value ≈ {p_val:.2e})', fontsize=14)
    plt.xlabel('Показатель % (Нагрузка/Затраты)', fontsize=12)
    plt.ylabel('Index (Доступность жилья)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    
    img_path = 'stat_corr.png'
    plt.savefig(img_path, bbox_inches='tight')
    plt.close()
    
    conclusion = "Корреляция значима" if p_val < 0.05 else "Корреляция не значима"
    return f"Корреляция (% и index): r = {r:.2f}, p-value = {p_val:.2e} ➡️ {conclusion}", img_path

def get_all_stats():
    """
    Главная функция, которую будет дергать бот.
    Она собирает результаты всех 4 тестов в один текст и возвращает список картинок.
    """
    logger.info("Начат сбор статистики (Пункт 4)")
    try:
        df = pd.read_csv('housing_data.csv')
    except FileNotFoundError:
        logger.error("Файл housing_data.csv не найден!")
        return "❌ Ошибка: Файл с данными не найден.", []

    res1, img1 = first_XI(df)
    res2, img2 = second_t(df)
    res3, img3 = tri_ANOVA(df)
    res4, img4 = chetire_kor_analiz(df)

    final_text = (
        "🧪 **Результаты статистического анализа (Пункт 4):**\n\n"
        f"🔹 {res1}\n\n"
        f"🔹 {res2}\n\n"
        f"🔹 {res3}\n\n"
        f"🔹 {res4}"
    )
    
    logger.info("Статистика (Пункт 4) успешно сформирована")
    return final_text, [img1, img2, img3, img4]