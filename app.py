import csv
import json
import requests
import time
from ratelimit import limits, sleep_and_retry
from fastapi import FastAPI
CALLS = 45
RATE_LIMIT = 61

@sleep_and_retry
@limits(calls=CALLS, period=RATE_LIMIT)
def check_limit():
    #print(time.localtime(time.time()))
    return

def print_info(a = '', b = '', c = '', x = ''):
    print(a , b, c, x)
    pass

def getIPinfo(ip):
    #check_limit()
    data = requests.get(f'http://ip-api.com/json/{ip}?fields=28176')
    #json.loads(requests.get(f'http://ip-api.com/json/{ip}?fields=28176').content)
    return data


def openCSV(fileName: str, option: str):
    
    csvdata = open(fileName, option)
    #csvdata = csv.DictReader()
    csvRead = csv.DictReader(csvdata)
    
    return csvRead, csvdata

def writeCSVList(fileName: str, CSVdata):
    fieldnames = list(CSVdata[0].keys())

    with open(fileName, 'w', newline='') as file:
    
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
    
        for i in CSVdata:
    
            writer.writerow(i)

def writeJson(fileName: str, data):
    with open(fileName, "w") as file:
    
        json.dump(data, file, indent=4)

app = FastAPI()


@app.get("/")
async def root():
    #importCSVname = input("Please enter the path to the data CSV file: ")
    resultcsv, csvfile= openCSV("test.csv", 'r')
    #print(csvfile.read())
    #print(csvfile)
    # = resultcsv[resultcsv[1]]
    #resultcsv = resultcsv[resultcsv[0]]
    #'test.csv'
    #resultcsv = openCSV('My Speedtest By Ookla Test Results.csv', 'r')

    resultData = []
    resultAv = {}
    numRe = 0
    tempint = 0

    for row in resultcsv:
        
        check_limit()
        ipInfo = getIPinfo(row['External Ip'])
        
        ipHeader = ipInfo.headers
        #print(ipHeader)
        try:
            ipInfoJson = ipInfo.json()
            #print_info(ipInfoJson)
            numRe += 1
            #print_info(row)
            if ipInfoJson['status'] == 'success':
            
                row['isp'] = ipInfoJson['isp']
                resultData.append(row)
                #print_info(f'#{numRe} - {ipInfoJson['isp']}')
                #resultData.setdefault(ipInfo['isp'], []).append(row)
                #resultData.append(row)

                resultAv.setdefault(ipInfoJson['isp'], {})
                resultAv[ipInfoJson['isp']].setdefault(row['ConnType'], {'aveDown': 0, 'aveUp': 0, 'ping': 0, 'testNum': 0})
                resultAv[ipInfoJson['isp']][row['ConnType']]['aveDown'] += float(row['Download Speed'])
                resultAv[ipInfoJson['isp']][row['ConnType']]['aveUp'] += float(row['Upload Speed'])
                resultAv[ipInfoJson['isp']][row['ConnType']]['ping'] += float(row['Latency'])
                resultAv[ipInfoJson['isp']][row['ConnType']]['testNum'] += 1
            
        except:
            print_info(ipInfo.content)
            print_info(ipHeader)
            pass
        
        #else:
        #if ipHeader['X-Rl'] == '0':
            #print(ipHeader)
            #writeCSVList(f'results({tempint+1}-{numRe}).csv.tmp', resultData)
            #tempint = numRe+1
            #time.sleep(float(ipHeader['X-Ttl'])+1)
            #resultData = []
            
    print_info(resultAv)
    #resultJson = input('Please enter the name for the resaults file: ')
    #writeCSVList(resultJson+'.csv', resultData)

    for isp in resultAv:
        for conTyp in resultAv[isp]:
            #print(resultAv[isp][conTyp]['aveUp'])
            resultAv[isp][conTyp]['aveUp'] /= resultAv[isp][conTyp]['testNum']
            resultAv[isp][conTyp]['aveDown'] /= resultAv[isp][conTyp]['testNum']
            resultAv[isp][conTyp]['ping'] /= resultAv[isp][conTyp]['testNum']
            #print(resultAv[isp][conTyp]['aveUp'])
    
    #csvfile.close()
    return resultAv
