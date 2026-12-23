import httpx, asyncio, json, sys
CODES=['7140201','7140202','7140203','7140204','7140205','7140206','7140208','7140209','7140210','7140211','7140212','7140213']
async def main():
    async with httpx.AsyncClient(base_url=__import__('os').getenv('QA_BASE','http://127.0.0.1:8765'),timeout=30) as c:
        tot=[]
        for trial in range(int(sys.argv[1])):
            sid=(await c.post('/api/sessions')).json()['session_id']
            rs=await asyncio.gather(*[c.post(f'/api/sessions/{sid}/favorites',json={'major_code':x}) for x in CODES])
            n=len((await c.get(f'/api/sessions/{sid}/favorites')).json()['items'])
            tot.append(n)
            if trial==0 or n>5: print(sid,[r.status_code for r in rs],[r.json() for r in rs if r.status_code==200], 'saved=',n)
        print('counts',tot)
asyncio.run(main())
