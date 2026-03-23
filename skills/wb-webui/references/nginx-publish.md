# Публикация кастомной страницы через nginx

## Где размещать файлы

- HTML/JS/CSS: `/var/www/static/`
- Route-конфиги: `/etc/nginx/includes/default.wb.d/*.conf`

## Вариант 1: прямой URL под `/static`

- `http://<wb-ip>/static/my-ui.html`
- или `http://<wb-ip>/static/my-ui/index.html`

## Вариант 2: отдельный route

Создать `/etc/nginx/includes/default.wb.d/my-ui.conf`, если нужен удобный URL `/my-ui/`:

```nginx
location ^~ /my-ui/ {
    alias /var/www/static/my-ui/;
    index index.html;
    try_files $uri $uri/ /my-ui/index.html;
}
```

Применить:

```bash
nginx -t
systemctl reload nginx
```

Проверить:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1/my-ui/
```

Ожидание: `200`.

## Проверка WebSocket-прокси `/mqtt`

Обычно в штатном конфиге уже есть:
- `location /mqtt { proxy_pass http://127.0.0.1:18883; ... }`

Проверить, что listener жив:

```bash
ss -tlnp | grep 18883
```

В веб-коде подключаться к `ws(s)://<same-host>/mqtt`, не к прямому `:18883`.

## Откат

- Удалить добавленный `my-ui.conf`.
- Удалить временные static-файлы, если они были тестовыми.
- Выполнить `nginx -t` и `systemctl reload nginx`.
