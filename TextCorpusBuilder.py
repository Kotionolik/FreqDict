class TextCorpusBuilder:

    @staticmethod
    def prepare_wikipedia_corpus(language_code: str, output_file: str, max_articles: int = 3000):
        try:
            import wikipediaapi

            wiki = wikipediaapi.Wikipedia('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', language_code)

            articles_text = []
            processed = 0

            page = wiki.page('Main_Page')

            if language_code == 'ru':
                page = wiki.page('Заглавная_страница')
            elif language_code == 'es':
                page = wiki.page('Wikipedia:Portada')

            to_process = [page]
            processed_titles = set()

            while to_process and processed < max_articles:
                current_page = to_process.pop(0)

                if current_page.title in processed_titles:
                    continue

                processed_titles.add(current_page.title)

                if current_page.exists():
                    articles_text.append(current_page.text)
                    processed += 1

                    for link in list(current_page.links.values())[:5]:
                        if link.title not in processed_titles:
                            to_process.append(link)

                if processed % 100 == 0:
                    print(f"Обработано статей: {processed}")

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write('\n\n'.join(articles_text))

            total_words = sum(len(text.split()) for text in articles_text)
            print(f"Собрано {processed} статей, примерно {total_words:,} слов")

        except ImportError:
            print("Для работы с Википедией установите: pip install wikipedia-api")
        except Exception as e:
            print(f"Ошибка при сборе корпуса из Википедии: {e}")