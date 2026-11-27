ENGLISH

# Keitaro Wrapper

A web application built with **FastAPI**, **SQLAlchemy**, **Alembic**, and **Vanilla JS / Tailwind CSS** to manage advertising campaigns and offers via the Keitaro Admin API (test / emulator environment).

## Key Features

- Create a campaign with two streams:
  - **Flow 1** — redirect to `https://google.com` with a country geo-filter (`country` -> `accept`).
  - **Flow 2** — target offers with automatic weight rebalancing so the total equals `100%`.
- Edit active offers on an existing campaign with dynamic weight recalculation and save updates back to the Keitaro API.
- Log created campaigns and offer snapshots locally in SQLite (`CampaignLog`) using SQLAlchemy and Alembic migrations.

## Tech Stack

- Python 3.11+
- FastAPI, Uvicorn, HTTPX, Pydantic
- SQLAlchemy, Alembic, SQLite
- HTML, Tailwind CSS, Vanilla JavaScript (`static/index.html`)

## Setup and Run

### 1. Clone the Repository and Create a Virtual Environment

```bash
git clone <YOUR_REPOSITORY_URL>
cd keitaro
python -m venv venv





RUSSIAN


# Keitaro Wrapper

Веб-приложение на базе **FastAPI**, **SQLAlchemy**, **Alembic** и **Vanilla JS / Tailwind CSS** для управления рекламными кампаниями и офферами через Keitaro Admin API (учебный стенд / эмулятор).

## Основные возможности

- Создание кампании с двумя потоками (streams):
  - **Flow 1** — редирект на `https://google.com` с гео-фильтром по выбранным странам (`country` -> `accept`).
  - **Flow 2** — целевые офферы с автоматическим перерасчётом долей так, чтобы сумма составляла ровно `100%`.
- Редактирование активных офферов существующей кампании с пересчётом весов и сохранением изменений в Keitaro API.
- Локальное логирование созданных кампаний и снимков офферов в SQLite (`CampaignLog`) через SQLAlchemy и миграции Alembic.

## Стек технологий

- Python 3.11+
- FastAPI, Uvicorn, HTTPX, Pydantic
- SQLAlchemy, Alembic, SQLite
- HTML, Tailwind CSS, Vanilla JavaScript (`static/index.html`)

## Установка и запуск

### 1. Клонирование репозитория и создание виртуального окружения

```bash
git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ>
cd keitaro
python -m venv venv