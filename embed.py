import chromadb
import os
from dotenv import load_dotenv
from openai import OpenAI
import chunk


load_dotenv()

embedding_client = OpenAI(
  api_key =os.getenv("OPENAI_API_KEY"),
  base_url = os.getenv("OPENAI_BASE_URL")
)

def embed(text:str)->list[float]:
  resp = embedding_client.embeddings.create(
    input = text,
    model = os.getenv('EMBEDDING_MODEL')
  )

  assert resp.data
  assert resp.data[0].embedding
  return resp.data[0].embedding

chroma_client = chromadb.PersistentClient('./chroma.db')
chroma_collection = chroma_client.get_or_create_collection('lihuchong')

def create_db():
  for idx, c in enumerate(chunk.get_chunks()):
    embedding = embed(c)
    chroma_collection.upsert(
      ids=str(idx),
      documents=c,
      embeddings=embedding
    )

def query_db(question:str):
  question_embedding = embed(question)
  resp = chroma_collection.query(
    query_embeddings = question_embedding,
    n_results = 5
  )
  assert resp['documents']
  return resp['documents'][0]

if __name__ == '__main__':
  # chunks = chunk.get_chunks()
  # print(f"chunk 块数： {len(chunks)}")
  # # print(f"{chunks[0]}")
  # print(embed(chunks[0]))
  # create_db()
  user_question = input("请输入问题：")
  chunks = query_db(user_question)
  prompt = "answer user's question according to the following context:"
  prompt += f"question: {user_question}\n"
  prompt += f"context: \n"
  for chunk in chunks:
    prompt += f"{chunk}\n"
    prompt += '--------------'

  result = embedding_client.chat.completions.create(
    model = os.getenv('MODEL_NAME'),
    messages=[ {"role": "system", "content": "你是一个基于知识库的智能问答助手。"},
        {"role": "user", "content": prompt}]
  )

  print(result.choices[0].message.content)