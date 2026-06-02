import subprocess
import boto3
import datetime

BUCKET = "eks-dr-backups-123456789012"
FILE_NAME = "backup.yaml"

s3 = boto3.client("s3")

def backup_cluster():

    print("Exporting Kubernetes resources...")

    with open(FILE_NAME, "w") as f:
        subprocess.call([
            "kubectl",
            "get",
            "all",
            "-o",
            "yaml"
        ], stdout=f)

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M")

    s3.upload_file(
        FILE_NAME,
        BUCKET,
        f"backups/{timestamp}-backup.yaml"
    )

    print("Backup uploaded to S3")

if __name__ == "__main__":
    backup_cluster()
