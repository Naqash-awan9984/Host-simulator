UAT URL:http://192.168.240.4:7902
SIM URL: http://localhost:7908

host-simulator.service

//////////BALANCE IQNUIRY

curl -X POST http://localhost:7908/BIWS/MBTransactions/MessageBroker/BalanceInquiry \
-H "Content-Type: application/json" \
-H "Accept: application/json" \
-d '{
"strAppID":"HOMEREMMIT01",
"strADC_TranCode":"477",
"strDate":"0903",
"strTime":"170746",
"intSTAN":"22271975",
"strToken":"7b165902986276cc0c3a86b08fdd2a0ba4c869a97c7225514c9c6a22c137a004",
"agentAccount":"TP_APP",
"channelId":"129",
"fromAccount":"100339391890001",
"stan":"074680"
}'


///////////////INTERNAL PAYMENT

curl -X POST http://localhost:7908/BIWS/MBTransactions/MessageBroker/Internal_Fund_Transfer \
-H "Content-Type: application/json" \
-H "Accept: application/json" \
-d '{
"strAppID":"HOMEREMMIT01",
"strADC_TranCode":"575",
"strDate":"0903",
"strTime":"224515",
"intSTAN":"56522247",
"strToken":"70b97130b24d4de257850cd4a2ea34c1b42187db74888224a283f7ffa9521475",
"TransmissionDateTime":"09032026",
"agentAccount":"CMS",
"amount":"50000.00",
"channelId":"103",
"fromAccount":"100340191130001",
"password":"ASsTigl3PY19oG0FBR9wGiF4+8cTTKtLsmqy6Q9Ehuc=",
"processingCode":"11",
"stan":"151626",
"toAccount":"100358629130100",
"accountTitle":"1link",
"fromAccountTitle":"JINGLE PAY LIMITED",
"userId":"priwsuser",
"Description":"",
"PurposeOfPayment":"Remittance",
"transactionType":"468",
"Reserve1":"JPL1042606882326883783"
}'

///////////////INTERNAL TITLE FETCH

curl -X POST http://localhost:7908/BIWS/MBTransactions/MessageBroker/InternalTitleFetch \
-H "Content-Type: application/json" \
-H "Accept: application/json" \
-d '{
"strAppID":"HOMEREMMIT01",
"strADC_TranCode":"478",
"strDate":"0904",
"strTime":"121400",
"intSTAN":"74953406",
"strToken":"787a11d0e1816f41f19a694df513bc04c1d9cdf892655d345f8adf06160bff8a",
"agentAccount":"CMS",
"amount":"1",
"channelId":"100",
"Account":"100339749440201",
"password":"ASsTigl3PY19oG0FBR9wGiF4+8cTTKtLsmqy6Q9Ehuc=",
"processingCode":"35",
"stan":"214013",
"userId":"vis",
"webService":"3000"
}'
