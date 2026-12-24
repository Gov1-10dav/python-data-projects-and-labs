

import pandas as pd
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

def plot_pie_chart(df):
    plt.figure(figsize=(8, 6))
    df['континент'].value_counts().plot(
        kind='pie', autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel")
    )
    plt.title('Распределение стран по континентам')
    plt.ylabel('')
    return plt.gcf()

def plot_scatter(df):
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=df, x='ratio', y='%', hue='континент', palette='Set2',
        s=80, edgecolor='k', alpha=0.7
    )
    plt.title('Зависимость между ratio и % ипотеки от дохода')
    plt.xlabel('ratio')
    plt.ylabel('% ипотеки от дохода')
    plt.legend(title='Континент', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    return plt.gcf()

def plot_violin(df):
    plt.figure(figsize=(10, 6))
    sns.violinplot(data=df, x='континент', y='ratio', palette='muted', inner='box')
    plt.title('Распределение ratio по континентам')
    plt.xlabel('Континент')
    plt.ylabel('ratio (соотношение цен к доходам)')
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    return plt.gcf()

def plot_histogram(df):
    plt.figure(figsize=(10, 6))
    for continent in df['континент'].unique():
        subset = df[df['континент'] == continent]
        plt.hist(subset['index'], bins=10, alpha=0.6, label=continent, edgecolor='black')
    plt.title('Распределение index по континентам')
    plt.xlabel('index')
    plt.ylabel('Количество стран')
    plt.legend(title='Континент')
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    return plt.gcf()

def generate_graph_images():
    try:
        df = pd.read_csv('housing_data.csv')
    except FileNotFoundError:
        return []

    image_files = []

    # Рисуем и сохраняем каждый график как отдельную PNG картинку
    fig1 = plot_pie_chart(df)
    fig1.savefig('graph_pie.png', bbox_inches='tight')
    plt.close(fig1)
    image_files.append('graph_pie.png')

    fig2 = plot_scatter(df)
    fig2.savefig('graph_scatter.png', bbox_inches='tight')
    plt.close(fig2)
    image_files.append('graph_scatter.png')

    fig3 = plot_violin(df)
    fig3.savefig('graph_violin.png', bbox_inches='tight')
    plt.close(fig3)
    image_files.append('graph_violin.png')

    fig4 = plot_histogram(df)
    fig4.savefig('graph_hist.png', bbox_inches='tight')
    plt.close(fig4)
    image_files.append('graph_hist.png')

    # Возвращаем список созданных файлов
    return image_files