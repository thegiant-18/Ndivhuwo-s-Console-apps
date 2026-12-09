import heapq # used for priority queue
import json  # used for saving/loading tasks

#Creating a task class
class Task:
    def __init__(self, description, due_date, priority, estimated_time):
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.estimated_time = estimated_time
        
    def __str__(self):
        return(f"Task: {self.description}\n"
               f"Due Date: {self.due_date}\n"
               f"Priority: {self.priority}\n"
               f"Estimated Time: {self.estimated_time}\n")

#Class a Scheduler class  
class Scheduler:
    def __init__(self):
        self.task_queue = [] # a list that will act as a priority que
    
    # Adding a new task
    def add_task(self, task):   
        heapq.heappush(self.task_queue, (task.priority, task))
        print("Task added successfully.")

    # Getting next task
    def retrieve_next_task(self):
        if self.task_queue:
            _, task = heapq.heappop(self.task_queue)
            print("Next task to complete:")
            print(task)
        else:
            print("No task available.")
            return None

    # Printing all the tasks 
    def print_tasks(self):
        if not self.task_queue:
            print("No task to display.")
            return
            print("\n ----Current Task List----")
            orted_tasks = sorted(self.task_queue, key=lambda x: x[0])
        for priority, task in sorted_tasks:
            print(task)
        print("-----------------------")

    # Save tasks to file
    def save_to_file(self, filename="tasks.json"):
        data = [{
            "description": task.description,
            "due_date": task.due_date,
            "priority": priority,
            "estimated_time": task.estimated_time
        } for priority, task in self.task_queue]

        with open(filename, "w") as f:
            json.dump(data, f, indent=4)
        print(f"Task saved to {filename}")

    # Loading task from file
    def load_from_file(self, filename="tasks.json"):
        try:
            with open(filename, "r") as f:
                data = json.load(f)

            self.task_queue = []

            for t in data:
                task = Task(t["description"], t["due_date"], t["priority"], t["estimated_time"])
                heapq.heappush(self.task_queue, (task.priority, task))
            print(f"Loaded {len(data)} tasks from {filename}")
        except FileNotFoundError:
            print("No saved task found.")
        except json.JSONDecodeError:
            print("Error: Invalid JSON format in the file.")

    #Creating a Main Menu
def main():
    scheduler = Scheduler()
    scheduler.load_from_file()

    while True:
        print("\n-------TASK SCHEDULER-------")
        print("1. Add a new task")
        print("2. Retrieve next task")
        print("3. View all the tasks")
        print("4. Save tasks")
        print("5. Load tasks")
        print("6. Exit")
        print("---------------------------")

        choice = input("Enter your choice (1-6): ")

        if choice == "1":
            desc = input("Enter task description: ")
            due = input("Enter due date (YYYY-MM-DD):: ")
            priority = int(input("Enter priority (1 = High, 5 = Low): "))
            est_time = float(input("Enter estimated time (hours): "))
            task = Task(desc, due, priority, est_time)
            scheduler.add_task(task)

        elif choice == "2":
            scheduler.retrieve_next_task()

        elif choice == "3":
            scheduler.print_tasks()

        elif choice == "4":
            scheduler.save_to_file()
                
        elif choice == "5":
            scheduler.load_from_file()

        elif choice == "6":
            scheduler.save_to_file()
            print("Exiting Task Schedule.")
            break

        else:
            print("Invalid option, please try agian (opt 1-6)")

if __name__ == "__main__":
    main()

    
