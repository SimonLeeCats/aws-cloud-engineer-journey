# Week 7 — Serverless: API Gateway, Lambda, DynamoDB and SQS

## Calling the API

![curl through API Gateway](api-gateway-curl.png)

## The Lambda function

![get-property Lambda function](lambda-get-property.png)

## Sending a message to SQS

![Sending an SQS message](sqs-send-message.png)

You’re receiving manually and never deleting, so every receive-message call bumps the counter. Three of those and your message lands in the DLQ — not because anything failed, but because you never acknowledged it.

## Request path

![API Gateway to Lambda to DynamoDB](api-lambda-dynamodb-diagram.png)
