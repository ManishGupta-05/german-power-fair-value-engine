from datetime import datetime
import os

def run():
    # create outputs folder if it doesn't exist
    os.makedirs("outputs", exist_ok=True)

    # write a simple log file
    now = datetime.now()
    with open("outputs/pipeline_log.txt", "w") as f:
        f.write(f"Pipeline ran successfully at: {now}")

    print("Pipeline executed successfully!")

if __name__ == "__main__":
    run()