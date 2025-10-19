import os
import json
import re
from collections import Counter, defaultdict
from typing import Dict, List
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
#from pyuca import Collator
import locale

locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')

import nltk
try:
    nltk.download('punkt_tab', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
except:
    pass


class FrequencyDictionaryApp:

    def __init__(self):
        self.dictionaries = {}
        self.current_language = None
        self.data_folder = "frequency_dicts"
        self.corpus_folder = "corpus"

        os.makedirs(self.data_folder, exist_ok=True)
        os.makedirs(self.corpus_folder, exist_ok=True)

        self.load_dictionaries()

        self.create_gui()

    def create_gui(self):
        self.root = tk.Tk()
        self.root.title("Частотный словарь - Анализатор текстов")
        self.root.geometry("1366x768")

        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))

        ttk.Label(control_frame, text="Язык:").grid(row=0, column=0, padx=5)
        self.language_var = tk.StringVar()
        self.language_combo = ttk.Combobox(control_frame, textvariable=self.language_var,
                                           values=['russian', 'english', 'spanish'],
                                           state='readonly', width=15)
        self.language_combo.grid(row=0, column=1, padx=5)
        self.language_combo.bind('<<ComboboxSelected>>', self.on_language_change)

        ttk.Button(control_frame, text="Загрузить тексты",
                   command=self.load_texts).grid(row=0, column=2, padx=5)
        ttk.Button(control_frame, text="Добавить тексты",
                   command=self.add_texts).grid(row=0, column=3, padx=5)
        ttk.Button(control_frame, text="Сохранить словарь",
                   command=self.save_current_dictionary).grid(row=0, column=4, padx=5)

        stats_frame = ttk.Frame(self.root, padding="10")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E))

        self.stats_label = ttk.Label(stats_frame, text="Статистика: не загружено",
                                     font=('Arial', 10))
        self.stats_label.grid(row=0, column=0)

        search_frame = ttk.Frame(self.root, padding="10")
        search_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))

        ttk.Label(search_frame, text="Поиск:").grid(row=0, column=0, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind('<KeyRelease>', self.on_search)

        ttk.Label(search_frame, text="Сортировка:").grid(row=0, column=2, padx=5)
        self.sort_var = tk.StringVar(value="freq_desc")
        sort_options = [
            ("По частоте ↓", "freq_desc"),
            ("По частоте ↑", "freq_asc"),
            ("По алфавиту А-Я", "alpha_asc"),
            ("По алфавиту Я-А", "alpha_desc")
        ]
        for idx, (text, value) in enumerate(sort_options):
            ttk.Radiobutton(search_frame, text=text, variable=self.sort_var,
                            value=value, command=self.update_display).grid(row=0, column=3 + idx, padx=5)

        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.tree = ttk.Treeview(main_frame, columns=('word', 'frequency'),
                                 show='headings', height=20)
        self.tree.heading('word', text='Слово')
        self.tree.heading('frequency', text='Частота')
        self.tree.column('word', width=300)
        self.tree.column('frequency', width=150)

        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        edit_frame = ttk.LabelFrame(self.root, text="Редактирование", padding="10")
        edit_frame.grid(row=3, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10)

        ttk.Label(edit_frame, text="Новое слово:").grid(row=0, column=0, pady=5)
        self.new_word_var = tk.StringVar()
        ttk.Entry(edit_frame, textvariable=self.new_word_var, width=25).grid(row=0, column=1, pady=5)
        ttk.Button(edit_frame, text="Добавить",
                   command=self.add_word).grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(edit_frame, text="Исправить слово:").grid(row=1, column=0, pady=5)
        self.old_word_var = tk.StringVar()
        ttk.Entry(edit_frame, textvariable=self.old_word_var, width=25).grid(row=1, column=1, pady=5)

        ttk.Label(edit_frame, text="На:").grid(row=2, column=0, pady=5)
        self.corrected_word_var = tk.StringVar()
        ttk.Entry(edit_frame, textvariable=self.corrected_word_var, width=25).grid(row=2, column=1, pady=5)
        ttk.Button(edit_frame, text="Исправить",
                   command=self.correct_word).grid(row=2, column=2, padx=5, pady=5)

        ttk.Button(edit_frame, text="Удалить выбранное слово",
                   command=self.delete_word, width=30).grid(row=3, column=0, columnspan=3, pady=10)

        process_frame = ttk.LabelFrame(self.root, text="Обработка текста", padding="10")
        process_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        self.text_input = scrolledtext.ScrolledText(process_frame, height=5, width=80)
        self.text_input.grid(row=0, column=0, columnspan=3, pady=5)

        ttk.Button(process_frame, text="Обработать текст",
                   command=self.process_text).grid(row=1, column=0, pady=5)

        self.root.columnconfigure(0, weight=3)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(3, weight=1)

        if self.dictionaries:
            first_lang = list(self.dictionaries.keys())[0]
            self.language_var.set(first_lang)
            self.on_language_change()

    def load_dictionaries(self):
        for filename in os.listdir(self.data_folder):
            if filename.endswith('.json'):
                lang = filename.replace('_dict.json', '')
                filepath = os.path.join(self.data_folder, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.dictionaries[lang] = json.load(f)
                    print(f"Словарь для {lang} загружен")
                except Exception as e:
                    print(f"Ошибка загрузки словаря {lang}: {e}")

    def save_current_dictionary(self):
        if not self.current_language or self.current_language not in self.dictionaries:
            messagebox.showwarning("Предупреждение", "Нет словаря для сохранения")
            return

        filepath = os.path.join(self.data_folder, f"{self.current_language}_dict.json")
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.dictionaries[self.current_language], f,
                          ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", f"Словарь {self.current_language} сохранен")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка сохранения: {e}")

    def process_texts(self, texts: List[str], language: str) -> Dict[str, int]:
        word_freq = Counter()

        if language == 'russian':
            pattern = r'[а-яА-ЯёЁ]+(?:-[а-яА-ЯёЁ]+)*'
        elif language == 'english':
            pattern = r"[a-zA-Z]+(?:[-'][a-zA-Z]+)*"
        else:
            pattern = r'[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+(?:-[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+)*'

        for text in texts:
            sentences = nltk.sent_tokenize(text.lower())
            for sentence in sentences:
                words = re.findall(pattern, sentence)
                word_freq.update(words)

        return dict(word_freq)

    def load_texts(self):
        if not self.current_language:
            messagebox.showwarning("Предупреждение", "Выберите язык")
            return

        files = filedialog.askopenfilenames(
            title="Выберите текстовые файлы",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )

        if not files:
            return

        progress_window = tk.Toplevel(self.root)
        progress_window.title("Обработка текстов")
        progress_window.geometry("300x100")

        progress_label = ttk.Label(progress_window, text="Обработка...")
        progress_label.pack(pady=10)

        progress_bar = ttk.Progressbar(progress_window, length=250, mode='indeterminate')
        progress_bar.pack(pady=10)
        progress_bar.start()

        def process():
            texts = []
            total_chars = 0

            for filepath in files:
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        texts.append(content)
                        total_chars += len(content)
                except Exception as e:
                    print(f"Ошибка чтения файла {filepath}: {e}")

            if texts:
                word_freq = self.process_texts(texts, self.current_language)
                self.dictionaries[self.current_language] = word_freq

                self.root.after(0, self.update_display)
                self.root.after(0, lambda: messagebox.showinfo("Успех",
                                                               f"Загружено {len(texts)} файлов\n"
                                                               f"Обработано {total_chars} символов\n"
                                                               f"Уникальных слов: {len(word_freq)}"))

            progress_window.destroy()

        thread = threading.Thread(target=process)
        thread.start()

    def add_texts(self):
        if not self.current_language:
            messagebox.showwarning("Предупреждение", "Выберите язык")
            return

        files = filedialog.askopenfilenames(
            title="Выберите текстовые файлы для добавления",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )

        if not files:
            return

        texts = []
        for filepath in files:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    texts.append(f.read())
            except Exception as e:
                print(f"Ошибка чтения файла {filepath}: {e}")

        if texts:
            new_freq = self.process_texts(texts, self.current_language)

            if self.current_language not in self.dictionaries:
                self.dictionaries[self.current_language] = {}

            current_dict = self.dictionaries[self.current_language]
            for word, freq in new_freq.items():
                current_dict[word] = current_dict.get(word, 0) + freq

            self.update_display()
            messagebox.showinfo("Успех", f"Добавлено {len(texts)} файлов")

    def on_language_change(self, event=None):
        self.current_language = self.language_var.get()
        if self.current_language not in self.dictionaries:
            self.dictionaries[self.current_language] = {}
        self.update_display()

    def update_display(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.current_language or self.current_language not in self.dictionaries:
            return

        dictionary = self.dictionaries[self.current_language]

        search_term = self.search_var.get().lower()
        filtered_dict = {word: freq for word, freq in dictionary.items()
                         if word.startswith(search_term)} if search_term else dictionary

        sort_type = self.sort_var.get()
        if sort_type == "freq_desc":
            sorted_items = sorted(filtered_dict.items(), key=lambda x: x[1], reverse=True)
        elif sort_type == "freq_asc":
            sorted_items = sorted(filtered_dict.items(), key=lambda x: x[1])
        elif sort_type == "alpha_asc":
            sorted_items = sorted(filtered_dict.items(), key=lambda dict_item: locale.strxfrm(dict_item[0]))
        else:
            sorted_items = sorted(filtered_dict.items(), key=lambda dict_item: locale.strxfrm(dict_item[0]), reverse=True)

        for word, freq in sorted_items[:1000]:
            self.tree.insert('', 'end', values=(word, freq))

        total_words = sum(dictionary.values())
        unique_words = len(dictionary)
        self.stats_label.config(text=f"Язык: {self.current_language} | "
                                     f"Всего слов: {total_words:,} | "
                                     f"Уникальных слов: {unique_words:,} | "
                                     f"Показано: {len(sorted_items)}")

    def on_search(self, event=None):
        self.update_display()

    def add_word(self):
        if self.current_language == 'russian':
            pattern = r'[а-яА-ЯёЁ]+(?:-[а-яА-ЯёЁ]+)*'
        elif self.current_language == 'english':
            pattern = r"[a-zA-Z]+(?:[-'][a-zA-Z]+)*"
        else:
            pattern = r'[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+(?:-[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+)*'
        word = self.new_word_var.get().strip().lower()
        if not (re.match(pattern, word)):
            word = None
        if not word:
            messagebox.showwarning("Предупреждение", "Введите правильное слово")
            return

        if not self.current_language:
            messagebox.showwarning("Предупреждение", "Выберите язык")
            return

        if self.current_language not in self.dictionaries:
            self.dictionaries[self.current_language] = {}

        if word in self.dictionaries[self.current_language]:
            messagebox.showwarning("Предупреждение", "Слово уже существует")
        else:
            self.dictionaries[self.current_language][word] = 0
            self.new_word_var.set("")
            self.update_display()
            messagebox.showinfo("Успех", f"Слово '{word}' добавлено")

    def correct_word(self):
        old_word = self.old_word_var.get().strip().lower()
        new_word = self.corrected_word_var.get().strip().lower()

        if self.current_language == 'russian':
            pattern = r'[а-яА-ЯёЁ]+(?:-[а-яА-ЯёЁ]+)*'
        elif self.current_language == 'english':
            pattern = r"[a-zA-Z]+(?:[-'][a-zA-Z]+)*"
        else:
            pattern = r'[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+(?:-[a-záéíóúñüA-ZÁÉÍÓÚÑÜ]+)*'
        if not (re.match(pattern, new_word)):
            new_word = None

        if not old_word or not new_word:
            messagebox.showwarning("Предупреждение", "Правильно заполните оба поля")
            return

        if not self.current_language or self.current_language not in self.dictionaries:
            messagebox.showwarning("Предупреждение", "Нет активного словаря")
            return

        dictionary = self.dictionaries[self.current_language]

        if old_word not in dictionary:
            messagebox.showwarning("Предупреждение", f"Слово '{old_word}' не найдено")
            return

        old_freq = dictionary.pop(old_word)
        dictionary[new_word] = dictionary.get(new_word, 0) + old_freq

        self.old_word_var.set("")
        self.corrected_word_var.set("")
        self.update_display()
        messagebox.showinfo("Успех",
                            f"Слово '{old_word}' исправлено на '{new_word}'\n"
                            f"Частота: {dictionary[new_word]}")

    def delete_word(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите слово для удаления")
            return

        item = self.tree.item(selection[0])
        word = item['values'][0]

        if messagebox.askyesno("Подтверждение",
                               f"Вы уверены, что хотите удалить слово '{word}'?\n"
                               f"Это действие нельзя отменить."):
            if self.current_language in self.dictionaries:
                self.dictionaries[self.current_language].pop(word, None)
                self.update_display()
                messagebox.showinfo("Успех", f"Слово '{word}' удалено")

    def process_text(self):
        text = self.text_input.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("Предупреждение", "Введите текст для обработки")
            return

        word_freq = self.process_texts([text], self.current_language)
        word_counter = Counter(word_freq)

        result_window = tk.Toplevel(self.root)
        result_window.title("Результаты обработки текста")
        result_window.geometry("500x400")

        result_text = scrolledtext.ScrolledText(result_window, height=20, width=60)
        result_text.pack(padx=10, pady=10)

        if len(list(word_counter.elements())) != 0:
            result_text.insert(tk.END, "NLTK - Анализ текста\n")
            result_text.insert(tk.END, "=" * 50 + "\n\n")
            result_text.insert(tk.END, f"Уникальных слов: {len(word_freq)}\n\n")
            result_text.insert(tk.END, "Топ-20 частых слов:\n")
            result_text.insert(tk.END, "-" * 30 + "\n")

            for word, freq in word_counter.most_common(20):
                result_text.insert(tk.END, f"{word}: {freq}\n")

            if self.current_language and messagebox.askyesno("Добавить в словарь",
                                                             "Добавить эти слова в текущий словарь?"):
                if self.current_language not in self.dictionaries:
                    self.dictionaries[self.current_language] = {}

                for word, freq in word_freq.items():
                    self.dictionaries[self.current_language][word] = \
                        self.dictionaries[self.current_language].get(word, 0) + freq

                self.update_display()
                messagebox.showinfo("Успех", "Слова добавлены в словарь")
        else:
            result_text.insert(tk.END, "NLTK - Анализ текста не выявил релевантных токенов\n")

    def run(self):
        self.root.mainloop()