import streamlit as st
import google.generativeai as genai
import os

st.title("Чат-бот с Gemini и Streamlit")

# --- Конфигурация Gemini API ---
# Попытка получить API-ключ из секретов Streamlit
# Если вы используете Streamlit Cloud, создайте файл .streamlit/secrets.toml
# и добавьте GOOGLE_API_KEY = "ВАШ_API_КЛЮЧ" (без кавычек вокруг значения)
try:
    GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
except KeyError:
    # Если ключ не найден в секретах, попробуем взять из переменных окружения
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Проверка, был ли найден API-ключ
if not GOOGLE_API_KEY:
    st.error("API-ключ Google Gemini не найден.")
    st.warning("Пожалуйста, добавьте GOOGLE_API_KEY в .streamlit/secrets.toml (для Streamlit Cloud) или в переменные окружения.")
    st.stop() # Останавливаем выполнение приложения, если ключа нет

genai.configure(api_key=GOOGLE_API_KEY)

# Инициализация модели Gemini
# Вы можете выбрать другую модель, например, "gemini-pro-vision" для мультимодальных задач
model = genai.GenerativeModel('gemini-pro-latest')
# --- Конец конфигурации Gemini API ---


# Инициализация истории чата, если ее нет
if "messages" not in st.session_state:
    st.session_state.messages = []

# Отображение предыдущих сообщений
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Поле для ввода сообщения пользователя
if prompt := st.chat_input("Напишите что-нибудь..."):
    # Добавляем сообщение пользователя в историю
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- Логика ответа бота с Gemini ---
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        try:
            # Преобразуем историю чата в формат, ожидаемый Gemini
            chat_history = []
            for msg in st.session_state.messages:
                # Gemini ожидает роль "model" для своих ответов, а не "assistant"
                role = "user" if msg["role"] == "user" else "model"
                chat_history.append({"role": role, "parts": [msg["content"]]})

            # Начинаем чат с модели, передавая всю историю для сохранения контекста
            # Отправляем всю историю, кроме последнего сообщения пользователя, чтобы модель не "видела" свой ответ
            chat = model.start_chat(history=chat_history[:-1]) # [-1] исключает текущее сообщение пользователя, если оно уже в истории

            # Отправляем текущий запрос пользователя
            response_stream = chat.send_message(prompt, stream=True)

            for chunk in response_stream:
                full_response += chunk.text
                message_placeholder.markdown(full_response + "▌") # Эффект печати

            message_placeholder.markdown(full_response) # Итоговый ответ

            # Добавляем ответ бота в историю
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            error_message = f"Произошла ошибка при получении ответа от Gemini: {e}"
            st.error(error_message)
            st.session_state.messages.append({"role": "assistant", "content": error_message})
    # --- Конец логики ответа бота с Gemini ---