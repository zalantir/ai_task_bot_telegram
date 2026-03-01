from ai_services.llm import get_llm

if __name__ == "__main__":
    llm = get_llm()

    text = "asdfghjkl!!!! ну короче ладно... срочно: заплатить за квартиру!!!"

    tasks = llm.extract_tasks(text)

    print("RESULT:")
    print(tasks)
