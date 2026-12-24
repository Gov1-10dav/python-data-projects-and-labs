import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats
import ast

# df=pd.read_csv('housing_data.csv')

# df['континент'] = df['континент'].astype(str)
# df['страна'] = df['страна'].astype(str)

# df1=df.sort_values(by='ratio', ascending=True).head(3)
# df2=df.sort_values(by='index', ascending=False).head(3)

# df_index=df['index'].value_counts().head(3)

# df2=df[df['index']>0.7]
# df2=df2[df2['%']>70]
# df22=len(df2)

# mode_ratio = df['ratio'].mode().head(1)
# median_ratio = df['ratio'].median()
# mean_ratio = df['ratio'].mean()
# variance_ratio = df['ratio'].var()


def get_task2_stats():
    try:
        # Читаем файл внутри функции, чтобы он загружался только при вызове
        df = pd.read_csv('housing_data.csv')
    except FileNotFoundError:
        return "❌ Файл housing_data.csv не найден. Сначала выполните парсинг."

    df['континент'] = df['континент'].astype(str)
    df['страна'] = df['страна'].astype(str)

    # Расчеты
    df1 = df.sort_values(by='ratio', ascending=True).head(3)
    df2 = df.sort_values(by='index', ascending=False).head(3)
    df_index = df['index'].value_counts().head(3)

    filtered_df = df[(df['index'] > 0.7) & (df['%'] > 70)]
    df22 = len(filtered_df)

    mode_ratio = df['ratio'].mode().iloc[0] # Берем первое значение моды чисто
    median_ratio = df['ratio'].median()
    mean_ratio = df['ratio'].mean()
    variance_ratio = df['ratio'].var()

    # Формируем красивый текст для бота
    result_text = (
        f"📊 **Результаты расчетов (Пункт 2):**\n\n"
        f"🔹 **Топ-3 стран с самым маленьким ratio:**\n{df1[['страна', 'ratio']].to_string(index=False)}\n\n"
        f"🔹 **Топ-3 стран с самым большим index:**\n{df2[['страна', 'index']].to_string(index=False)}\n\n"
        f"🔹 **Топ-3 самых частых index:**\n{df_index.to_string()}\n\n"
        f"🔹 **Количество стран (index > 0.7 и % > 70):** {df22}\n\n"
        f"🔹 **Статистика для ratio:**\n"
        f"Мода: {mode_ratio:.2f}\n"
        f"Медиана: {median_ratio:.2f}\n"
        f"Среднее: {mean_ratio:.2f}\n"
        f"Дисперсия: {variance_ratio:.2f}"
    )
    
    return result_text
