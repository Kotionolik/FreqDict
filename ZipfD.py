import json
import math
import matplotlib.pyplot as plt
from collections import Counter
import numpy as np
from typing import Dict, List, Tuple
import pandas as pd


class CorpusStatisticalAnalysis:

    def __init__(self, frequency_dict_path: str):

        with open(frequency_dict_path, 'r', encoding='utf-8') as f:
            self.frequency_dict = json.load(f)

        self.sorted_words = sorted(
            self.frequency_dict.items(),
            key=lambda x: x[1],
            reverse=True
        )

        self.total_words = sum(self.frequency_dict.values())
        print(f"Загружено {len(self.frequency_dict)} уникальных слов")
        print(f"Общее количество слов: {self.total_words:,}")

    def analyze_zipf_law(self, plot_path: str, top_n: int = 100) -> Tuple[float, pd.DataFrame]:
        """
        Задание 1: Анализ закона Ципфа

        Args:
            top_n: количество слов для анализа

        Returns:
            Средний коэффициент Ципфа и таблица результатов
        """
        print("\n" + "=" * 60)
        print("ЗАДАНИЕ 1: ЗАКОН ЦИПФА")
        print("=" * 60)

        results = []
        zipf_constants = []

        for rank, (word, freq) in enumerate(self.sorted_words[:100], 1):
            zipf_constant = freq * rank
            zipf_constants.append(zipf_constant)

            results.append({
                'Ранг': rank,
                'Слово': word,
                'Частота (f)': freq,
                'f·r': zipf_constant,
                'log(r)': math.log10(rank),
                'log(f)': math.log10(freq) if freq > 0 else 0
            })

        df = pd.DataFrame(results)
        avg_constant = np.mean(zipf_constants)
        std_constant = np.std(zipf_constants)

        print(f"\nСредний коэффициент Ципфа (c): {avg_constant:.2f}")
        print(f"Стандартное отклонение: {std_constant:.2f}")
        print(f"Коэффициент вариации: {(std_constant / avg_constant) * 100:.2f}%")

        # Вывод первых 20 слов
        print("\nТоп-20 слов:")
        print(df[['Ранг', 'Слово', 'Частота (f)', 'f·r']].head(20).to_string(index=False))

        # Построение графиков
        self._plot_zipf_graphs(df, avg_constant, plot_path)

        return avg_constant, df

    def _plot_zipf_graphs(self, df: pd.DataFrame, avg_constant: float, plot_path: str):
        """Построение графиков для закона Ципфа"""
        fig, axes = plt.subplots(2, figsize=(15, 12))

        # График 1: Частота от ранга
        axes[0].plot(df['Ранг'], df['Частота (f)'], 'b-', linewidth=2)
        axes[0].set_xlabel('Ранг (r)', fontsize=12)
        axes[0].set_ylabel('Частота (f)', fontsize=12)
        axes[0].set_title('Закон Ципфа: Частота от ранга', fontsize=14, fontweight='bold')
        axes[0].grid(True, alpha=0.3)

        # График 3: Константа Ципфа
        axes[1].plot(df['Ранг'], df['f·r'], 'g-', linewidth=2, label='f·r')
        axes[1].axhline(y=avg_constant, color='r', linestyle='--',
                           linewidth=2, label=f'Среднее = {avg_constant:.2f}')
        axes[1].set_xlabel('Ранг', fontsize=12)
        axes[1].set_ylabel('f·r', fontsize=12)
        axes[1].set_title('Коэффициент Ципфа (f·r)', fontsize=14, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print("\nГрафики сохранены в файл: zipf_law_analysis.png")
        plt.show()

    def analyze_empirical_zipf(self, plot_path: str, max_length: int = 8) -> pd.DataFrame:
        """
        Задание 2: Эмпирический закон Ципфа
        Проверка обратной зависимости длины слова от частоты

        Args:
            max_length: максимальная длина слова для анализа

        Returns:
            Таблица результатов
        """
        print("\n" + "=" * 60)
        print("ЗАДАНИЕ 2: ЭМПИРИЧЕСКИЙ ЗАКОН ЦИПФА")
        print("=" * 60)

        # Берем самые частотные слова (служебные)
        function_words = []
        for word, freq in self.sorted_words[:200]:
            if len(word) <= max_length:
                function_words.append({
                    'Слово': word,
                    'Длина': len(word),
                    'Частота': freq,
                    'Относительная частота': freq / self.total_words
                })

        df = pd.DataFrame(function_words)

        # Группировка по длине
        length_stats = df.groupby('Длина').agg({
            'Частота': ['mean', 'sum', 'count']
        }).round(2)

        print("\nСтатистика по длине слов:")
        print(length_stats)

        # Вывод примеров
        print("\nПримеры служебных слов (топ-30):")
        print(df[['Слово', 'Длина', 'Частота']].head(30).to_string(index=False))

        # Построение графика
        self._plot_empirical_zipf(df, plot_path)

        return df

    def _plot_empirical_zipf(self, df: pd.DataFrame, plot_path: str):
        """Построение графиков для эмпирического закона"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))

        # График 1: Средняя частота по длине
        length_avg = df.groupby('Длина')['Частота'].mean()
        axes[0].bar(length_avg.index, length_avg.values, color='steelblue', alpha=0.7)
        axes[0].set_xlabel('Длина слова', fontsize=12)
        axes[0].set_ylabel('Средняя частота', fontsize=12)
        axes[0].set_title('Эмпирический закон Ципфа: Длина vs Частота',
                          fontsize=14, fontweight='bold')
        axes[0].grid(True, alpha=0.3, axis='y')

        # График 2: Scatter plot
        axes[1].scatter(df['Длина'], df['Частота'], alpha=0.5, s=50, color='coral')
        axes[1].set_xlabel('Длина слова', fontsize=12)
        axes[1].set_ylabel('Частота', fontsize=12)
        axes[1].set_title('Распределение: Длина vs Частота',
                          fontsize=14, fontweight='bold')
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print("\nГрафик сохранен в файл: empirical_zipf.png")
        plt.show()

    def calculate_juilland_d(self, corpus_texts: List[str], plot_path: str,
                             num_segments: int = 4,
                             top_n: int = 50) -> pd.DataFrame:
        """
        Задание 3: Расчет коэффициента D Жуйана

        Args:
            corpus_texts: список текстов корпуса
            num_segments: количество сегментов для разбиения
            top_n: количество слов для анализа

        Returns:
            Таблица с коэффициентами D
        """
        print("\n" + "=" * 60)
        print("ЗАДАНИЕ 3: КОЭФФИЦИЕНТ D ЖУЙАНА")
        print("=" * 60)
        print(f"Количество сегментов: {num_segments}")

        # Объединяем все тексты и разбиваем на сегменты
        full_text = ' '.join(corpus_texts)
        words_list = full_text.lower().split()

        segment_size = len(words_list) // num_segments
        segments = []

        for i in range(num_segments):
            start_idx = i * segment_size
            end_idx = start_idx + segment_size if i < num_segments - 1 else len(words_list)
            segments.append(words_list[start_idx:end_idx])

        print(f"\nРазмер каждого сегмента: ~{segment_size:,} слов")

        # Анализ топ-N слов
        results = []

        for rank, (word, total_freq) in enumerate(self.sorted_words[:top_n], 1):
            # Подсчет частот в каждом сегменте
            segment_freqs = [segment.count(word) for segment in segments]

            # Средняя частота (μ)
            mu = np.mean(segment_freqs)

            # Стандартное отклонение (σ)
            sigma = np.std(segment_freqs, ddof=1)

            # Коэффициент D Жуйана
            if mu > 0:
                D = 1 - (sigma / (mu * math.sqrt(num_segments - 1)))
                D = max(0, min(1, D))  # Ограничиваем от 0 до 1
                D *= 100
            else:
                D = 0

            # Относительная частота
            rel_freq = (total_freq / self.total_words) * 100

            results.append({
                'Ранг': rank,
                'Слово': word,
                'Частота': total_freq,
                'Отн. частота (%)': f"{rel_freq:.4f}",
                'μ': f"{mu:.2f}",
                'σ': f"{sigma:.2f}",
                'D': f"{D:.4f}",
                'Сегменты': segment_freqs
            })

        df = pd.DataFrame(results)

        print("\nТаблица результатов (топ-20):")
        print(df[['Ранг', 'Слово', 'Частота', 'Отн. частота (%)',
                  'μ', 'σ', 'D']].head(20).to_string(index=False))

        # Статистика по коэффициенту D
        d_values = [float(d) for d in df['D']]
        print(f"\nСтатистика коэффициента D:")
        print(f"Среднее значение: {np.mean(d_values):.4f}")
        print(f"Медиана: {np.median(d_values):.4f}")
        print(f"Мин: {np.min(d_values):.4f}, Макс: {np.max(d_values):.4f}")

        # Построение графика
        self._plot_juilland_d(df, plot_path)

        return df

    def _plot_juilland_d(self, df: pd.DataFrame, plot_path: str):
        """Построение графиков для коэффициента Жуйана"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))

        # График 1: Коэффициент D по рангу
        d_values = [float(d) for d in df['D']]
        ranks = df['Ранг'].values

        axes[0].plot(ranks, d_values, 'o-', linewidth=2, markersize=6, color='purple')
        axes[0].axhline(y=80, color='g', linestyle='--', label='Высокая равномерность (80)')
        axes[0].axhline(y=50, color='orange', linestyle='--', label='Средняя равномерность (50)')
        axes[0].set_xlabel('Ранг слова', fontsize=12)
        axes[0].set_ylabel('Коэффициент D', fontsize=12)
        axes[0].set_title('Коэффициент D Жуйана по рангу', fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        # График 2: Распределение коэффициента D
        axes[1].hist(d_values, bins=20, color='teal', alpha=0.7, edgecolor='black')
        axes[1].axvline(x=np.mean(d_values), color='r', linestyle='--',
                        linewidth=2, label=f'Среднее = {np.mean(d_values):.3f}')
        axes[1].set_xlabel('Значение коэффициента D', fontsize=12)
        axes[1].set_ylabel('Количество слов', fontsize=12)
        axes[1].set_title('Распределение коэффициента D', fontsize=14, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print("\nГрафик сохранен в файл: juilland_coefficient.png")
        plt.show()

    def save_results_to_excel(self, juilland_df: pd.DataFrame,
                              filename: str = 'statistical_analysis_results.xlsx'):
        """Сохранение всех результатов в Excel файл"""
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            juilland_df[['Слово', 'Отн. частота (%)', 'Ранг', 'D']].to_excel(writer,
                                                  sheet_name='Коэффициент Жуйана',
                                                  index=False)

        print(f"\n✓ Все результаты сохранены в файл: {filename}")


def CompleteAnalysis(dict_path: str, excel_path: str, corpus_path: str, plot_zipf: str, plot_empirical: str, plot_juilland: str):
    analyzer = CorpusStatisticalAnalysis(dict_path)
    zipf_constant, zipf_df = analyzer.analyze_zipf_law(plot_zipf, top_n=100)
    empirical_df = analyzer.analyze_empirical_zipf(plot_empirical, max_length=8)
    corpus_texts = []
    try:
        with open(corpus_path, 'r', encoding='utf-8') as f:
            corpus_texts.append(f.read())

        if corpus_texts:
            juilland_df = analyzer.calculate_juilland_d(
                corpus_texts,
                plot_juilland,
                num_segments=4,
                top_n=500
            )
        else:
            print("\n⚠ Тексты корпуса не найдены. Пропускаем расчет коэффициента Жуйана.")
            juilland_df = pd.DataFrame()
    except Exception as e:
        print(f"\n⚠ Ошибка при загрузке корпуса: {e}")
        juilland_df = pd.DataFrame()
    if not juilland_df.empty:
        analyzer.save_results_to_excel(juilland_df, excel_path)


def main():

    dict_path_en = 'frequency_dicts/english_dict.json'
    excel_path_en = 'statistical_analysis_results_en.xlsx'
    corpus_path_en = 'corpus/english_corpus.txt'
    zipf_law_analysis_en = 'zipf_law_analysis_en.png'
    empirical_zipf_en = 'empirical_zipf_en.png'
    juilland_coefficient_en = 'juilland_coefficient_en.png'
    dict_path_ru = 'frequency_dicts/russian_dict.json'
    excel_path_ru = 'statistical_analysis_results_ru.xlsx'
    corpus_path_ru = 'corpus/russian_corpus.txt'
    zipf_law_analysis_ru = 'zipf_law_analysis_ru.png'
    empirical_zipf_ru = 'empirical_zipf_ru.png'
    juilland_coefficient_ru = 'juilland_coefficient_ru.png'
    dict_path_es = 'frequency_dicts/spanish_dict.json'
    excel_path_es = 'statistical_analysis_results_es.xlsx'
    corpus_path_es = 'corpus/spanish_corpus.txt'
    zipf_law_analysis_es = 'zipf_law_analysis_es.png'
    empirical_zipf_es = 'empirical_zipf_es.png'
    juilland_coefficient_es = 'juilland_coefficient_es.png'

    print("Статистический анализ текстового корпуса")
    print("Лабораторная работа №2")
    print("=" * 60)
    print("Английский корпус:")
    print("=" * 60)
    CompleteAnalysis(dict_path_en, excel_path_en, corpus_path_en, zipf_law_analysis_en, empirical_zipf_en, juilland_coefficient_en)
    print("=" * 60)
    print("Русский корпус:")
    print("=" * 60)
    #CompleteAnalysis(dict_path_ru, excel_path_ru, corpus_path_ru, zipf_law_analysis_ru, empirical_zipf_ru, juilland_coefficient_ru)
    print("=" * 60)
    print("Испанский корпус:")
    print("=" * 60)
    #CompleteAnalysis(dict_path_es, excel_path_es, corpus_path_es, zipf_law_analysis_es, empirical_zipf_es, juilland_coefficient_es)
    print("\n" + "=" * 60)
    print("Анализ завершен!")
    print("=" * 60)


if __name__ == "__main__":
    main()