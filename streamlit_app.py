import streamlit as st

st.title("Привет, бот!")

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

    # Логика ответа бота
    if prompt.lower() == "привет!":
        response = "Привет! Как дела?"
    else:
        response = "Я пока что умею отвечать только на 'Привет!'."

    # Добавляем ответ бота в историю
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
        