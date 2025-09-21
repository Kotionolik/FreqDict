from FrequencyDictionary import FrequencyDictionaryApp
from TextCorpusBuilder import TextCorpusBuilder
import os



print("=" * 60)
print("ЧАСТОТНЫЙ СЛОВАРЬ - Система анализа текстов")
print("=" * 60)
print("\nИспользуемые библиотеки:")
print("- NLTK: токенизация и базовая обработка")
print("- TextBlob: анализ тональности и извлечение фраз")
print("- SpaCy: извлечение сущностей и морфологический анализ")
print("\nТребования к корпусу:")
print("- Минимум 1 млн словоупотреблений на язык")
print("- Поддержка 3 языков: русский, английский, испанский")
print("\nЗапуск графического интерфейса...")
print("-" * 60)

app = FrequencyDictionaryApp()

if not app.dictionaries and len(os.listdir(app.corpus_folder)) == 0:
    print("\nВНИМАНИЕ: Словари и корпуса текстов не найдены!")
    print("Необходимо загрузить текстовые корпуса через меню 'Загрузить тексты'")
    print("\nРекомендации по сбору корпусов:")
    print("1. Скачайте тексты с Project Gutenberg (английский)")
    print("2. Используйте дампы Википедии (все языки)")
    print("3. Соберите новостные архивы или литературу")
    print("\nДля автоматического сбора корпуса из Википедии:")
    print("corpus_builder = TextCorpusBuilder()")
    print("corpus_builder.prepare_wikipedia_corpus('ru', 'corpus/russian_corpus.txt')")
    #corpus_builder = TextCorpusBuilder()
    #corpus_builder.prepare_wikipedia_corpus('ru', 'corpus/russian_corpus.txt')
    #corpus_builder.prepare_wikipedia_corpus('en', 'corpus/english_corpus.txt')
    #corpus_builder.prepare_wikipedia_corpus('es', 'corpus/spanish_corpus.txt')

app.run()