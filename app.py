import streamlit as st
from utils.parse_pdf import get_file_contents
from utils.quiz_master import get_summarizer_chain, get_quiz_chain, create_llm

# Sidebar for Gemini Key
st.sidebar.title("Settings")
st.sidebar.subheader("Enter your Gemini Key")
gemini_key = st.sidebar.text_input("Gemini Key", type="password")
st.session_state['gemini_key'] = st.session_state.get('gemini_key') or gemini_key

# Main Content
st.title("Quiz Generator App")
st.write("This is a simple quiz generator application. Upload the topic you want to learn about and get a quiz generated for you!")

if not st.session_state.get('gemini_key'):
    st.warning("Please enter your Gemini Key in the sidebar to use the app.")
else:
    llm = create_llm(st.session_state['gemini_key'])
    st.session_state['is_session_in_progress'] = True if st.session_state.get('is_session_in_progress') is not None else False
    st.session_state['quiz_topic_content'] = st.session_state.get('quiz_topic_content')


    if st.session_state.get('quiz_topic_content'):
        st.button("Start New Quiz", type='primary', on_click=lambda: st.session_state.update({'is_session_in_progress': False, 'quiz_topic_content': None, 'is_quiz_answered': False}))
        

    input_toggle = st.toggle("Enter text directly", value=False)
    quiz_topic_content = None

    if input_toggle:
        user_input_text = st.text_area("Enter the text you want to generate a quiz for:", height=400)
        if st.button("Submit Text"):
            quiz_topic_content = user_input_text
            st.toast("Text submitted successfully!")
            st.session_state['is_session_in_progress'] = True

    else:
        uploaded_file = st.file_uploader("Choose a file (upload a PDF document)", type="pdf")
        quiz_topic_content = get_file_contents(uploaded_file) if uploaded_file else None
        st.session_state['is_session_in_progress'] = True

    st.session_state['quiz_topic_content'] = quiz_topic_content or st.session_state.get('quiz_topic_content')


    if st.session_state.get('is_session_in_progress') and st.session_state['quiz_topic_content'] is not None:
        if 'content_summary' not in st.session_state:
            print('in')
            content_summary_chain = get_summarizer_chain(llm)
            summary = content_summary_chain.invoke({'content': st.session_state['quiz_topic_content']})
            st.session_state['content_summary'] = summary.summary
        
        st.subheader('Content Summary:')
        st.markdown(f">{st.session_state['content_summary']}")

        st.header('All the Best! Generating your quiz...')
        if 'quiz' not in st.session_state:
            print('in')
            quiz_chain = get_quiz_chain(llm)
            quiz = quiz_chain.invoke({'content': quiz_topic_content})
            st.session_state['quiz'] = quiz.dict()

        st.header('Here is your quiz:')
        answers = []
        with st.form(key='quiz_form'):
            for idx, question in enumerate(st.session_state['quiz']['questions'], start=1):
                st.subheader(f"Q{idx}: {question['question']}")
                selected_answer = st.radio("Choose your answer", question['options'], key=f"question_{idx}", index=None)
                answers.append({'question': question, 'selected_answer': selected_answer, 'correct_answer': question['correct_answer']})
            form_submit_button = st.form_submit_button("Submit Quiz", type="primary")
            if form_submit_button:
                st.session_state['is_quiz_answered'] = True
        
        if st.session_state.get('is_quiz_answered'):
            score = sum([1 for ans in answers if ans['selected_answer'] == ans['correct_answer']])
            st.header(f'Your Score is: {score} / {len(st.session_state['quiz']['questions'])}')
            for idx, question in enumerate(st.session_state['quiz']['questions'], start=1):
                with st.expander(f"Q{idx}: {question['question']}"):
                    correct_option = chr(ord('A') + question['options'].index(question['correct_answer']))
                    st.write(f"{correct_option}. {question['correct_answer']}")
                    if answers[idx-1]['selected_answer'] == question['correct_answer']:
                        st.badge("Correct", icon=":material/check:", color="green")
                    else:
                        st.badge("Wrong", icon=":material/close:", color="red")