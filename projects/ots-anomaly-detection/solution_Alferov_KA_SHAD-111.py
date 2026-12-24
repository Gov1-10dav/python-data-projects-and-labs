import argparse
import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def detect(df):
    if 'BrandinDelivery' in df.columns:
        filtered_df = df[(df['CategoryNameDelivery'].notna()) & (df['BrandinDelivery'] == 1)]
    else:
        filtered_df = df[df['CategoryNameDelivery'].notna()]
    group_cols = ['SubjectID', 'researchdate', 'CategoryNameDelivery', 'Brand']
    if 'BrandID' in filtered_df.columns:
        group_cols.append('BrandID')
    grouped = filtered_df.groupby(group_cols, as_index=False).size()
    grouped.rename(columns={'size': 'count_rows'}, inplace=True)

    if 'Weight' in filtered_df.columns:
        weights = filtered_df[['SubjectID', 'researchdate', 'Weight']].drop_duplicates()
        if weights.duplicated(["SubjectID", "researchdate"]).any():
            raise ValueError("Weight must be constant per subject and date")
        grouped = grouped.merge(weights, on=['SubjectID', 'researchdate'], how='left')
        grouped['daily_ots'] = grouped['count_rows'] * grouped['Weight']
    else:
        grouped['daily_ots'] = grouped['count_rows']

    thresholds = grouped.groupby(['CategoryNameDelivery', 'Brand'])['daily_ots'].quantile(0.99).reset_index()
    thresholds.rename(columns={'daily_ots': 'threshold'}, inplace=True)
    global_min_threshold = grouped['daily_ots'].quantile(0.95)
    merged = grouped.merge(thresholds, on=['CategoryNameDelivery', 'Brand'], how='left')
    anomalies = merged[(merged['daily_ots'] > merged['threshold']) & (merged['daily_ots'] > global_min_threshold)]
    anomalies = anomalies.copy()
    pairs = anomalies[['SubjectID', 'researchdate']].drop_duplicates()
    return grouped, anomalies, pairs, global_min_threshold


def run(demo=False):
    base = Path(__file__).resolve().parent
    data_path = base / ("demo-input/events.parquet" if demo else "data_train")
    output_dir = base / ("demo-output" if demo else "output")
    plots_dir = output_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    grouped, anomalies, to_delete, floor = detect(pd.read_parquet(data_path))
    anomalies["score"] = anomalies["daily_ots"]
    anomalies["reason"] = "OTS > p99 группы и p95 выборки"
    anomalies["global_p95"] = floor
    if "BrandID" not in anomalies:
        anomalies["BrandID"] = ""
    anomalies.to_csv(output_dir / "anomaly_reasons.csv", index=False, encoding="utf-8-sig")
    to_delete.to_csv(output_dir / "anomalies.csv", index=False, encoding="utf-8-sig")
    print(f"Глобальный порог p95: {floor}")
    print(f"Аномальных групп: {len(anomalies)}")
    print(f"Уникальных пар респондент — день: {len(to_delete)}")

    clean_data = grouped.merge(to_delete, on=['SubjectID', 'researchdate'], how='left', indicator=True)
    clean_data = clean_data[clean_data['_merge'] == 'left_only'].drop(columns=['_merge'])



    ots_before = grouped.groupby('researchdate')['daily_ots'].sum()
    ots_after = clean_data.groupby('researchdate')['daily_ots'].sum().reindex(ots_before.index, fill_value=0)
    plt.figure(figsize=(9, 4.2))
    plt.plot(ots_before.index.astype(str), ots_before.values, marker='o', label='До фильтрации', color='#bb5329')
    plt.plot(ots_after.index.astype(str), ots_after.values, marker='o', label='После фильтрации', color='#007970')
    plt.title('Дневной OTS на синтетических данных' if demo else 'Дневной OTS')
    plt.grid(axis='y', alpha=.2)
    plt.xlabel('Дата')
    plt.ylabel('Суммарный OTS')
    dates_1 = ots_before.index.astype(str)
    plt.xticks(ticks=range(0, len(dates_1), 1 if demo else 5), labels=dates_1[::1 if demo else 5], rotation=30, fontsize=9)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, 'total_ots_before_after.png'))
    plt.close()

    cat_before = grouped.groupby('CategoryNameDelivery')['daily_ots'].sum()
    cat_after = clean_data.groupby('CategoryNameDelivery')['daily_ots'].sum()
    cat_change = ((cat_after - cat_before) / cat_before * 100).fillna(0)
    top_cat_change = cat_change.sort_values().head(20)
    plt.figure(figsize=(9, 4.2))
    top_cat_change.plot(kind='bar', color='steelblue')
    plt.title('Топ-20 категорий с наибольшим снижением OTS (%)')
    plt.xlabel('Категория')
    plt.ylabel('Изменение (%)')
    plt.axhline(0, color='black', linewidth=0.8)
    plt.xticks(rotation=30, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, 'category_ots_change.png'))
    plt.close()


    if to_delete.empty:
        return
    anomalies_per_day = to_delete.groupby('researchdate').size()
    plt.figure(figsize=(9, 4.2))
    anomalies_per_day.plot(kind='bar', color='darkorange')
    plt.title('Количество аномальных респондентов по дням')
    plt.xlabel('Дата')
    plt.ylabel('Количество')
    dates_3 = anomalies_per_day.index.astype(str)
    plt.xticks(ticks=range(0, len(dates_3), 5), labels=dates_3[::5], rotation=30, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, 'daily_anomaly_count.png'))
    plt.close()


def show_anomalous_queries(subject_id, date_val, raw_df):
    """Возвращает таблицу поисковых запросов для выбранного респондента и дня."""
    user_queries = raw_df[(raw_df['SubjectID'] == subject_id) & (raw_df['researchdate'] == date_val)]
    columns_to_show = ['SubjectID', 'researchdate', 'CategoryNameDelivery', 'Brand']
    if 'QueryText' in user_queries.columns:
        columns_to_show.append('QueryText')

    return user_queries[columns_to_show]
def plot_before_after_distribution(raw_df, delete_df, column_name, title):
    """Строит столбчатую диаграмму до/после по любому категориальному столбцу."""
    if column_name not in raw_df.columns:
        print(f"Столбец {column_name} отсутствует в данных.")
        return
    temp_df = raw_df.copy()
    temp_df['ots'] = temp_df['Weight'] if 'Weight' in temp_df.columns else 1
    ots_before = temp_df.groupby(column_name)['ots'].sum()
    clean_df = temp_df.merge(delete_df, on=['SubjectID', 'researchdate'], how='left', indicator=True)
    clean_df = clean_df[clean_df['_merge'] == 'left_only']
    ots_after = clean_df.groupby(column_name)['ots'].sum()
    df_plot = pd.DataFrame({'OTS До': ots_before, 'OTS После': ots_after}).fillna(0)
    df_plot.plot(kind='bar', figsize=(10, 6), color=['red', 'green'])
    plt.title(title)
    plt.ylabel('Суммарный OTS')
    plt.xlabel(column_name)
    plt.xticks(rotation=45, fontsize=8)
    plt.tight_layout()
    plt.show()

def plot_brand_ots_change(raw_df, delete_df, brand_name):
    """Строит линейный график изменения OTS по дням для выбранного бренда."""
    if 'Brand' not in raw_df.columns:
        return
    temp_df = raw_df[raw_df['Brand'] == brand_name].copy()
    if temp_df.empty:
        print(f"Бренд {brand_name} не найден.")
        return
    temp_df['ots'] = temp_df['Weight'] if 'Weight' in temp_df.columns else 1
    ots_before = temp_df.groupby('researchdate')['ots'].sum()
    clean_df = temp_df.merge(delete_df, on=['SubjectID', 'researchdate'], how='left', indicator=True)
    clean_df = clean_df[clean_df['_merge'] == 'left_only']
    ots_after = clean_df.groupby('researchdate')['ots'].sum()
    plt.figure(figsize=(10, 6))
    dates = ots_before.index.astype(str)
    plt.plot(dates, ots_before.values, label='OTS До', color='red')
    plt.plot(ots_after.index.astype(str), ots_after.values, label='OTS После', color='green')
    plt.title(f'Изменение OTS по дням для бренда: {brand_name}')
    plt.xlabel('Дата')
    plt.ylabel('OTS')
    plt.xticks(ticks=range(0, len(dates), 5), labels=dates[::5], rotation=45, fontsize=8)
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Use generated data and a separate output directory")
    run(parser.parse_args().demo)
