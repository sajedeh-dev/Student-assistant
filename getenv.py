import os
from dotenv import load_dotenv
did_it_work = load_dotenv(override=True)
print(did_it_work)
app_name= os.environ["APP_NAME"]