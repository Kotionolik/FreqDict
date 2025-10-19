from FrequencyDictionary import FrequencyDictionaryApp
from TextCorpusBuilder import TextCorpusBuilder
import os


print("\nЗапуск графического интерфейса...")


app = FrequencyDictionaryApp()

if not app.dictionaries and len(os.listdir(app.corpus_folder)) == 0:
    print("\nВНИМАНИЕ: Словари и корпуса текстов не найдены!")
    #corpus_builder = TextCorpusBuilder()
    #corpus_builder.prepare_wikipedia_corpus('ru', 'corpus/russian_corpus.txt')
    #corpus_builder.prepare_wikipedia_corpus('en', 'corpus/english_corpus.txt')
    #corpus_builder.prepare_wikipedia_corpus('es', 'corpus/spanish_corpus.txt')

app.run()