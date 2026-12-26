from engine import ROOT
from mcp import Client, StdioServerParameters
import asyncio,json,sys

def connect(actor="CLI"):
    return Client(StdioServerParameters(command=sys.executable,env={"DEMO_ACTOR":actor},args=[str(ROOT/"server.py")]))

async def request(client,name,args):
    reply = await client.call_tool(name,args)
    return json.loads(reply.content[0].text)

async def smoke():
    async with connect() as client:
        print(await request(client,"calculator",dict(a=5,b=2,op="+")))

if __name__=="__main__":
    asyncio.run(smoke())
from threading import Thread
from queue import Queue, Empty
from concurrent.futures import Future

class Session:
    def __init__(self,actor):
        self.actor=actor
        self.tasks = Queue()
        self.worker = Thread(target=self.run,daemon=True)
        self.worker.start()

    def run(self):
        asyncio.run(self.serve())

    async def serve(self):
        async with connect(self.actor) as client:
            while True:
                try:
                    item = await asyncio.to_thread(self.tasks.get,True,300)
                except Empty:
                    break
                if item is None:
                    break
                name,args,future = item
                try:
                    future.set_result(await request(client,name,args))
                except Exception as exc:
                    future.set_exception(exc)

    def send(self,name,args):
        future = Future()
        self.tasks.put((name,args,future))
        return future.result(timeout=25)

    def close(self):
        self.tasks.put(None)
