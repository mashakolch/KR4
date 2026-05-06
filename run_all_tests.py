# run_all_tests.py
import subprocess

def run_all_assignments():
    print("=" * 50)
    print("Запуск всех заданий")
    print("=" * 50)
    
    print("\n1. Запуск миграций Alembic...")
    try:
        from app.database import engine, Base
        Base.metadata.create_all(bind=engine)
        print("Миграции выполнены успешно")
    except Exception as e:
        print(f"Ошибка при миграциях: {e}")
    
    print("\n2. Запуск тестов обработки ошибок и валидации...")
    subprocess.run(["pytest", "tests/test_main.py", "-v"])
    
    print("\n3. Запуск асинхронных тестов...")
    subprocess.run(["pytest", "tests/test_async.py", "-v"])
    
    print("\n" + "=" * 50)
    print("Все тесты завершены!")
    print("=" * 50)

if __name__ == "__main__":
    run_all_assignments()