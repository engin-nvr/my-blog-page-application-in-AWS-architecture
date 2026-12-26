# Blog application on an AWS architecture

A Django blog designed to run behind CloudFront and a load balancer on AWS, with RDS for data, S3 for uploads, and passwords in SSM Parameter Store.

The Django application, the first version of the Lambda function and the project brief come from [Clarusway](https://clarusway.com). My part is the DevOps side: the AWS deployment, configuration and secrets, storage setup, the container image, local run and tests. I also updated the application to a supported Django version and fixed several bugs.

![AWS architecture](project.jpg)

- **Traffic:** Route 53 sends users to CloudFront, then to an Application Load Balancer and an Auto Scaling group in private subnets. If the site is unhealthy, Route 53 fails over to a static page on S3.
- **Data:** MySQL on RDS in a private subnet. Uploads go to S3 through a VPC endpoint.
- **Events:** each upload to S3 starts a Lambda function that writes the object name to DynamoDB.

This repository holds the application code and configuration. It has no Terraform or CloudFormation code for the diagram.

![Blog home page](outcome.png)

## What is inside

| Path | Content |
| --- | --- |
| `src/` | Django project: `blog` and `users` apps, settings in `cblog/settings.py` |
| `Dockerfile`, `compose.yaml` | Container image and a local run with MySQL |
| `lambda_function.py` | S3 event to DynamoDB |
| `S3_Static_Website/` | Failover page |

## Run it locally

```bash
export DB_PASSWORD="$(openssl rand -hex 16)" SECRET_KEY="$(openssl rand -hex 32)"
docker compose up -d --build
docker compose exec blog python manage.py migrate
docker compose exec -e DB_USER=root blog python manage.py test
```

Open http://127.0.0.1:8000. Delete everything with `docker compose down -v`. `podman-compose` works too.

## Settings

All values come from environment variables. Nothing secret is stored in Git.

| Variable | Meaning |
| --- | --- |
| `SECRET_KEY` | Django secret key, required |
| `ALLOWED_HOSTS` | Host names, separated by commas |
| `DB_HOST`, `DB_NAME`, `DB_PORT` | Database address, for example the RDS endpoint |
| `DB_SSM_PREFIX` | Reads `<prefix>/username` and `<prefix>/password` from SSM |
| `DB_USER`, `DB_PASSWORD` | Used only when `DB_SSM_PREFIX` is empty |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket for uploads. When empty, uploads stay on the local disk |
| `AWS_REGION` | Default `us-east-1` |
| `EMAIL_BACKEND` | Default prints mails to the log |
| `TABLE_NAME` | DynamoDB table, used by the Lambda function |

The bucket can stay private, the app creates temporary links for the images. Upload `src/media_root/django.jpg` and `avatar.png` to the `media/` folder of the bucket, they are the default images.

## Limits

- Tested in December 2026 in local containers with MySQL 8.4. The AWS part was **not run again** after these changes, to avoid cost. SSM and S3 access are therefore untested in this version.
- Load balancer health checks use the server IP as host name. Django answers them with 400 unless that IP is in `ALLOWED_HOSTS`.
