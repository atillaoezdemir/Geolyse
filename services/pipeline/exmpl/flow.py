import asyncio

from prefect import flow
from dotenv import load_dotenv
import os

load_dotenv()
print("PREFECT_API_URL =", os.getenv("PREFECT_API_URL"))
@flow(name="my-flow")
def my_flow():
    print("Hello from Prefect")



if __name__ == "__main__":
    asyncio.run(my_flow.serve(name="my-deployment"))  # type: ignore