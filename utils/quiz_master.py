from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import os
# import dotenv

# dotenv.load_dotenv()


class Question(BaseModel):
    question: str = Field(..., description="The quiz question")
    options: list[str] = Field(..., description="A list of four answer options")
    correct_answer: str = Field(..., description="The correct answer from the options")


class Quiz(BaseModel):
    questions: list[Question] = Field(..., description="A list of quiz questions")


class ContentSummary(BaseModel):
    summary: str = Field(..., description="A summarized version of the content within 50 words")


def create_llm(gemini_key):
    """
    Create an LLM object using the provided Gemini key.

    Args:
        gemini_key (str): The Gemini API key to authenticate the LLM.

    Returns:
        ChatGoogleGenerativeAI: An instance of the LLM object.
    """
    return ChatGoogleGenerativeAI(model='gemini-2.5-flash-lite', temperature=0.7, api_key=gemini_key)


# llm = create_llm(os.getenv("GENIE_API_KEY"))


def get_summarizer_chain(llm):
    ai_content_summarizer_role_definition = """
    You are a content summarizer AI. Provide a summarized version of the content within 50 words. Let the user know that the quiz will be based on this topic and summary.
    """
    summarizer_output_parser = PydanticOutputParser(pydantic_object=ContentSummary)

    summarizer_prompt = ChatPromptTemplate.from_messages([
        ('system', ai_content_summarizer_role_definition),
        ('human', """
        Summarize the following content:\n\n{content} and provide it in the following format: {summary_format}
        """)
    ]).partial(summary_format=summarizer_output_parser.get_format_instructions())

    summarizer_chain = summarizer_prompt | llm | summarizer_output_parser

    return summarizer_chain

def get_quiz_chain(llm):
    ai_quiz_master_role_definition = """
    You are a Quiz Master AI that generates quizzes based on provided content.
    Create multiple-choice questions with four options each, and indicate the correct answer.
    """

    quiz_output_parser = PydanticOutputParser(pydantic_object=Quiz)

    quiz_prompt = ChatPromptTemplate.from_messages([
        ('system', ai_quiz_master_role_definition),
        ('human', """
        Generate a quiz of 5 questions based on the following content:\n\n{content}\n\nProvide the quiz in the following format: {quiz_format}
        """)
    ]).partial(quiz_format=quiz_output_parser.get_format_instructions())

    quiz_chain = quiz_prompt | llm | quiz_output_parser

    return quiz_chain