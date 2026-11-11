import services.prompt_eval
import json

def create_dataset_filejson():
    dataset = services.prompt_eval.generate_dataset()
    with open (file="dataset.json", mode="w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

def run_eval():
    with open(file="dataset.json", mode="r", encoding="utf-8") as f:
        dataset = json.load(f)
    return services.prompt_eval.run_eval(dataset)

if __name__ == "__main__":
    results = run_eval()
    print(json.dumps(results, indent=2))
    #create_dataset_filejson()