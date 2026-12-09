# RekoGram

Приватный мессенджер на своём сервере (Teamgram / MTProto). Это репозиторий-источник
для установки iOS-клиента через **LiveContainer / SideStore / AltStore**.

## Добавить источник (LiveContainer / SideStore / AltStore)

```
https://raw.githubusercontent.com/pomuks228-code/RekoGram/main/source.json
```

После сборки IPA также доступен через GitHub Pages:

```
https://pomuks228-code.github.io/RekoGram/source.json
```

## Установка в LiveContainer

1. LiveContainer → **+** → **Install from URL**.
2. Вставь прямую ссылку на IPA:
   `https://github.com/pomuks228-code/RekoGram/releases/latest/download/RekoGram.ipa`
3. Дождись установки, открой **RekoGram** внутри LiveContainer.
4. Телефон вводи как `+77777777777` (или `+777` + до 8 цифр), код — `12345`.

IPA не подписан — это нормально для LiveContainer: он подписывает приложение
сам при установке (сертификатом, которым подписан сам LiveContainer).

## Сеть

Сейчас клиент настроен на **локальный адрес**: `192.168.1.109:10443`.
Телефон должен быть в той же Wi-Fi-сети, что и сервер. Чтобы адрес не менялся,
закрепи `192.168.1.109` за ПК в настройках роутера (DHCP reservation).

Адрес можно поменять в готовом IPA без пересборки:

```
python3 tools/repack_ipa.py RekoGram.ipa RekoGram-new.ipa <host> <port>
```

## Вход

- сервер: **RekoGram** (флаг 🇷🇺 Россия)
- код входа: **`12345`**
- владелец: `+777 7777 7777`
- обычные номера: `+777` + до 8 цифр (`+777 0000 0000 … +777 9999 9999`)

## Что здесь

- `source.json` — каталог приложения для LiveContainer/SideStore/AltStore
- `icon.png` — иконка
- Releases — готовый `RekoGram.ipa`

> IPA появится в Releases после сборки iOS-клиента (GitHub Actions, macOS).
