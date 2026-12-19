# Graph-Lab

> Десктопный редактор графов на Python/Tkinter: ориентированные и неориентированные графы, матрицы смежности и инцидентности, степени вершин.
>
> Desktop graph editor built with Python and Tkinter: directed and undirected graphs, adjacency and incidence matrices, vertex degrees.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-stdlib-FFD43B?style=flat-square&logo=python&logoColor=black)](https://docs.python.org/3/library/tkinter.html)
[![CI](https://github.com/isqra/Graph-Lab/actions/workflows/ci.yml/badge.svg)](https://github.com/isqra/Graph-Lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

![Интерфейс Graph-Lab](docs/screenshot.png)

## About / О проекте

Graph-Lab — учебное приложение для построения и анализа графов. Вершины и связи добавляются мышью на холсте, а матрицы и степени рассчитываются автоматически. Проект сделан на стандартной библиотеке Python: единственная зависимость — `tkinter`, которая входит в поставку Python на Windows.

Graph-Lab is an educational graph editor. Vertices and connections are added with the mouse, while matrices and degrees are calculated automatically. It uses only the Python standard library; the only GUI dependency is `tkinter`, bundled with Python on Windows.

## Features / Возможности

- **Два типа графов** — неориентированный и ориентированный, переключение через меню.
- **Редактор на холсте** — добавление, перемещение и удаление вершин, рёбер и дуг.
- **Подписи связей** — автоматические метки `e1`, `e2`, ... у каждого ребра/дуги.
- **Матрица смежности** — отдельное окно; клик по ячейке подсвечивает соответствующую связь на графе.
- **Матрица инцидентности** — для ориентированного графа учитывает направление (`1` / `-1`).
- **Анализ степеней** — степени вершин, полустепени захода/исхода и проверка леммы о рукопожатиях.
- **Ограничения** — до 100 вершин и до 500 связей, защита от слишком близких вершин.

## Controls / Управление

| Режим | Действие |
| --- | --- |
| **Добавить вершины** | Клик по пустому месту холста |
| **Соединить рёбра** | Клик по первой вершине, затем по второй |
| **Перемещать вершины** | Зажать вершину и перетащить |
| **Удалить ребро** | Клик по первой вершине, затем по второй |
| **Удалить вершину** | Клик по вершине; связанные связи удаляются автоматически |
| **Матрица смежности** | Открывает таблицу; клик по ячейке подсвечивает связь |
| **Матрица инцидентности** | Открывает таблицу «вершина × связь» |

При смене типа графа существующие связи удаляются после подтверждения — вершины сохраняются.

## Tech stack / Стек

| Layer | Technology |
| --- | --- |
| Language | Python 3.10+ |
| GUI | Tkinter / ttk |
| Packaging | PyInstaller |
| Runtime dependencies | нет (только стандартная библиотека) |

## Architecture / Архитектура

Приложение разделено на модули с одной ответственностью:

| Модуль | Ответственность |
| --- | --- |
| `graph_lab/model.py` | Модель графа: вершины, рёбра/дуги, подписи, матрицы смежности и инцидентности, степени. Не зависит от Tkinter. |
| `graph_lab/renderer.py` | Отрисовка графа на `tk.Canvas`: вершины, связи, подписи, подсветка. |
| `graph_lab/matrix_view.py` | Окна матриц смежности и инцидентности и обработка клика по ячейке. |
| `graph_lab/app.py` | Контроллер и UI: виджеты, режимы, обработка мыши, связь модели с отрисовкой. |
| `Graph-Lab.py` | Точка входа: создаёт окно и запускает `mainloop`. |

The graph model (`model.py`) has no Tkinter dependency and is covered by unit tests. Canvas rendering lives in `renderer.py`, matrix windows in `matrix_view.py`, and the Tkinter controller in `app.py`; `Graph-Lab.py` only starts the application.

## Project structure / Структура

```text
.
├── Graph-Lab.py            # Entry point
├── graph_lab/
│   ├── __init__.py
│   ├── app.py              # Tkinter UI, modes and event handling
│   ├── matrix_view.py      # Adjacency / incidence matrix windows
│   ├── model.py            # Graph model, matrices and degrees
│   └── renderer.py         # Canvas rendering
├── tests/
│   └── test_model.py       # Unit tests for the graph model
├── docs/
│   └── screenshot.png
├── Graph Lab.spec          # PyInstaller build spec
├── requirements-dev.txt    # PyInstaller for building the exe
└── .github/workflows/ci.yml
```

## Run / Запуск

```bash
git clone https://github.com/isqra/Graph-Lab.git
cd Graph-Lab
python Graph-Lab.py
```

Требуется Python 3.10+ с Tkinter.

- **Windows / macOS** — Tkinter уже входит в Python.
- **Linux** — при необходимости установите пакет: `sudo apt install python3-tk`.

## Build a Windows executable / Сборка exe

```bash
pip install -r requirements-dev.txt
pyinstaller "Graph Lab.spec"
```

Готовый файл появится в `dist/Graph Lab.exe`. Папки `build/` и `dist/` в git не попадают — готовые сборки стоит прикреплять к [GitHub Releases](https://github.com/isqra/Graph-Lab/releases).

## Testing / Тесты

```bash
python -m unittest discover -s tests -v
```

Unit-тесты проверяют модель графа: добавление и удаление вершин, подписи связей, матрицы смежности и инцидентности, степени. CI компилирует `Graph-Lab.py`, пакет `graph_lab` и тесты, затем запускает `unittest`.

The unit tests cover the graph model (vertices, connections, edge labels, matrices and degrees). CI compiles all Python sources and runs the tests.

## Known limitations / Ограничения

- нет сохранения и загрузки графа, экспорта матриц и изображений;
- не поддерживаются петли и кратные рёбра;
- при смене типа графа все связи удаляются;
- интерфейс полностью на русском языке;
- автотестами покрыта модель графа; GUI-сценарии и окна матриц требуют дисплея и в CI не запускаются.

## License / Лицензия

[MIT](LICENSE) © 2026 jcode (isqra)
