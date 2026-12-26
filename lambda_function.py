import os
from urllib.parse import unquote_plus

import boto3


def lambda_handler(event, context):
    table = boto3.resource('dynamodb').Table(os.environ.get('TABLE_NAME', 'aws-my-dynamo'))
    for record in event['Records']:
        key = unquote_plus(record['s3']['object']['key'])  # S3 sends the key URL-encoded
        table.put_item(Item={
            'id': key.split('/')[-1],
            'timestamp': record['eventTime'],
            'Event': record['eventName'].split(':')[0].removeprefix('Object'),
        })
    return 'Lambda success'
