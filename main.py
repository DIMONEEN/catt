import requests
import json
import os


def main():
    print("=== Резервное копирование картинок с котиИками ===")

    # Получаем данные от пользовотеля
    text = input("Введите текст для картинки: ")
    token = input("Введите токен Я.Д: ")

    if not text or not token:
        print("Ошибка: нужно ввести текст и токен!")
        return

    try:
        # 1. Получаем картинку с котярой
        print("Получаем картинку с котярой...")
        url = f"https://cataas.com/cat/says/{text}"
        response = requests.get(url)

        if response.status_code != 200:
            print("Не удалось получить котю")
            return

        # Сохраняем временно
        temp_file = "temp_cat.jpg"
        with open(temp_file, 'wb') as f:
            f.write(response.content)

        file_size = os.path.getsize(temp_file)
        print(f"Картинка получена! Размер: {file_size} байт")

        # 2. Создаем имя файла из текста
        file_name = ""
        for char in text:
            if char.isalnum():
                file_name += char
            else:
                file_name += "_"
        file_name = file_name + ".jpg"

        # 3. Загружаем на Я.Д
        print("Загружаем на Яндекс.Диск...")

        # Создаем папку PD-136
        folder_url = "https://cloud-api.yandex.net/v1/disk/resources"
        headers = {"Authorization": f"OAuth {token}"}

        # Создаём папку
        requests.put(folder_url, headers=headers, params={"path": "PD-136"})

        # Получаем ссылку для загрузки
        upload_url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
        params = {
            "path": f"PD-136/{file_name}",
            "overwrite": "true"
        }

        response = requests.get(upload_url, headers=headers, params=params)
        upload_data = response.json()

        # Загружаем файл
        with open(temp_file, 'rb') as f:
            requests.put(upload_data['href'], files={'file': f})

        print("Файл успешно загружен на Яндекс.Диск!")

        # 4. Сохраняем информацию в JSON
        backup_info = {
            "filename": file_name,
            "size_bytes": file_size,
            "text": text,
            "folder": "PD-136"
        }

        # Читаем имеющиеся данные
        all_data = []
        if os.path.exists("backup_info.json"):
            with open("backup_info.json", "r") as f:
                all_data = json.load(f)

        # Добавляем новые данные
        all_data.append(backup_info)

        # Сохраняем
        with open("backup_info.json", "w") as f:
            json.dump(all_data, f, indent=2)

        print("Информация сохранена в backup_info.json")

    except Exception as e:
        print(f"Произошла ошибка: {e}")

    # Удаляем временный файл
    if os.path.exists("temp_cat.jpg"):
        os.remove("temp_cat.jpg")


if __name__ == "__main__":
    main()