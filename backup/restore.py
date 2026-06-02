import boto3
import subprocess
import sys

BUCKET = "eks-dr-backups-123456789012"

s3 = boto3.client("s3")

def download_latest_backup():

    response = s3.list_objects_v2(
        Bucket=BUCKET,
        Prefix="backups/"
    )

    files = response.get("Contents", [])

    latest = sorted(files, key=lambda x: x["LastModified"], reverse=True)[0]

    file_name = "/tmp/backup.yaml"

    s3.download_file(
        BUCKET,
        latest["Key"],
        file_name
    )

    return file_name


def apply_to_cluster(file_path):

    subprocess.call([
        "kubectl",
        "apply",
        "-f",
        file_path
    ])


if __name__ == "__main__":

    print("Restoring DR cluster...")

    file_path = download_latest_backup()

    apply_to_cluster(file_path)

    print("Restore completed")
