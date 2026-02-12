from abc import ABC, abstractmethod
import os


class Person(ABC):
    # Абстрактный базовый класс для всех участников системы
    def __init__(self, name):
        self.__name = name  # Инкапсуляция 
    
    @property
    def name(self):
        return self.__name
    
    @abstractmethod
    def display_info(self):
        # Абстрактный метод для отображения информации
        pass

class Book:
    # Класс книги с инкапсулированными данными
    def __init__(self, title, author, status="available"):
        self.__title = title
        self.__author = author
        self.__status = status  
    
    @property
    def title(self):
        return self.__title
    
    @property
    def author(self):
        return self.__author
    
    @property
    def status(self):
        return self.__status
    
    def set_status(self, new_status):
        if new_status in ["available", "borrowed"]:
            self.__status = new_status
    
    def __str__(self):
        return f"«{self.__title}» ({self.__author}) — {self.__status}"
    
    def to_file_format(self):
        return f"{self.__title}|{self.__author}|{self.__status}"

class User(Person):
    # Класс пользователя библиотеки
    def __init__(self, name):
        super().__init__(name)
        self.__borrowed_books = []  # Список кортежей 
    
    def borrow_book(self, title, author):
        self.__borrowed_books.append((title, author))
    
    def return_book(self, title, author):
        try:
            self.__borrowed_books.remove((title, author))
            return True
        except ValueError:
            return False
    
    def get_borrowed_books(self):
        return self.__borrowed_books[:]
    
    def display_info(self):
        # Полиморфизм: реализация абстрактного метода для пользователя
        print(f"\nПользователь: {self.name}")
        if self.__borrowed_books:
            print("Взятые книги:")
            for title, author in self.__borrowed_books:
                print(f"  • «{title}» ({author})")
        else:
            print("Нет взятых книг")

class Librarian(Person):
    # Класс библиотекаря
    def __init__(self, name):
        super().__init__(name)
    
    def display_info(self):
        # Полиморфизм: реализация абстрактного метода для библиотекаря
        print(f"\nБиблиотекарь: {self.name}")

class Library:
    # Центральный класс управления библиотекой
    def __init__(self):
        self.__books = []
        self.__users = []
        self.__librarians = []
        self.__data_loaded = False
    
    def load_data(self):
        # Загрузка данных из текстовых файлов

        # Загрузка книг
        if os.path.exists("books.txt"):
            with open("books.txt", "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) == 3:
                        self.__books.append(Book(parts[0], parts[1], parts[2]))
        
        # Загрузка пользователей
        if os.path.exists("users.txt"):
            with open("users.txt", "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if parts and parts[0]:
                        user = User(parts[0])
                        if len(parts) > 1 and parts[1]:
                            borrowed = parts[1].split(";")
                            for book_data in borrowed:
                                if book_data:
                                    book_parts = book_data.split(",")
                                    if len(book_parts) == 2:
                                        user.borrow_book(book_parts[0], book_parts[1])
                        self.__users.append(user)
        
        # Загрузка библиотекарей
        if os.path.exists("librarians.txt"):
            with open("librarians.txt", "r", encoding="utf-8") as f:
                for line in f:
                    name = line.strip()
                    if name:
                        self.__librarians.append(Librarian(name))
        
        # Создание дефолтного библиотекаря при первом запуске
        if not self.__librarians:
            self.__librarians.append(Librarian("Администратор"))
            self.save_librarians()
        
        self.__data_loaded = True
    
    def save_data(self):
        # Сохранение всех данных в текстовые файлы
        if not self.__data_loaded:
            return
        
        self.save_books()
        self.save_users()
        self.save_librarians()
        print("\nДанные успешно сохранены!")
    
    def save_books(self):
        with open("books.txt", "w", encoding="utf-8") as f:
            for book in self.__books:
                f.write(book.to_file_format() + "\n")
    
    def save_users(self):
        with open("users.txt", "w", encoding="utf-8") as f:
            for user in self.__users:
                borrowed = ";".join([f"{t},{a}" for t, a in user.get_borrowed_books()])
                f.write(f"{user.name}|{borrowed}\n")
    
    def save_librarians(self):
        with open("librarians.txt", "w", encoding="utf-8") as f:
            for librarian in self.__librarians:
                f.write(f"{librarian.name}\n")
    
    def find_user(self, name):
        return next((u for u in self.__users if u.name == name), None)
    
    def find_librarian(self, name):
        return next((l for l in self.__librarians if l.name == name), None)
    
    def find_available_book(self, title, author):
        return next((b for b in self.__books 
                    if b.title == title and b.author == author and b.status == "available"), None)
    
    def find_borrowed_book(self, title, author):
        return next((b for b in self.__books 
                    if b.title == title and b.author == author and b.status == "borrowed"), None)
   
    def add_book(self, title, author):
        self.__books.append(Book(title, author))
        return True
    
    def remove_book(self, title, author):
        # Удаляет доступные книги 
        for i, book in enumerate(self.__books):
            if book.title == title and book.author == author:
                if book.status == "available":
                    del self.__books[i]
                    return True, "Книга удалена"
                else:
                    return False, "Нельзя удалить выданную книгу"
        return False, "Книга не найдена"
    
    def register_user(self, name):
        if self.find_user(name):
            return False, "Пользователь с таким именем уже существует"
        self.__users.append(User(name))
        return True, "Пользователь зарегистрирован"
    
    def get_all_users(self):
        return self.__users[:]
    
    def get_all_books(self):
        return self.__books[:]
    
    def get_available_books(self):
        return [b for b in self.__books if b.status == "available"]
    
    def borrow_book(self, user, title, author):
        book = self.find_available_book(title, author)
        if not book:
            return False, "Книга недоступна или не найдена"
        
        book.set_status("borrowed")
        user.borrow_book(title, author)
        return True, "Книга успешно взята"
    
    def return_book(self, user, title, author):
        if (title, author) not in user.get_borrowed_books():
            return False, "Вы не брали эту книгу"
        
        book = self.find_borrowed_book(title, author)
        if not book:
            # Книга была удалена из системы, но пользователь её вернул
            user.return_book(title, author)
            return True, "Книга возвращена (но была удалена из системы)"
        
        book.set_status("available")
        user.return_book(title, author)
        return True, "Книга успешно возвращена"

def main():
    library = Library()
    library.load_data()
    
    try:
        while True:
            print("СИСТЕМА УПРАВЛЕНИЯ БИБЛИОТЕКОЙ")
            print("1. Войти как библиотекарь")
            print("2. Войти как пользователь")
            print("0. Выйти и сохранить данные")
            choice = input("\nВаш выбор: ").strip()
            
            if choice == "0":
                break
            
            elif choice == "1":  # Роль библиотекаря
                name = input("Введите имя библиотекаря: ").strip()
                librarian = library.find_librarian(name)
                if not librarian:
                    print("Библиотекарь не найден!")
                    continue
                
                while True:
                    print("МЕНЮ БИБЛИОТЕКАРЯ")
                    print("1. Добавить новую книгу")
                    print("2. Удалить книгу")
                    print("3. Зарегистрировать пользователя")
                    print("4. Показать всех пользователей")
                    print("5. Показать все книги")
                    print("0. Выйти из роли")
                    action = input("\nВаш выбор: ").strip()
                    
                    if action == "0":
                        break
                    elif action == "1":
                        title = input("Название книги: ").strip()
                        author = input("Автор: ").strip()
                        if title and author:
                            library.add_book(title, author)
                            print("Книга добавлена")
                        else:
                            print("Название и автор обязательны!")
                    elif action == "2":
                        title = input("Название книги: ").strip()
                        author = input("Автор: ").strip()
                        success, msg = library.remove_book(title, author)
                        print(f"{'✅' if success else '❌'} {msg}")
                    elif action == "3":
                        name = input("Имя нового пользователя: ").strip()
                        success, msg = library.register_user(name)
                        print(f"{'✅' if success else '❌'} {msg}")
                    elif action == "4":
                        users = library.get_all_users()
                        if not users:
                            print("Нет зарегистрированных пользователей")
                        else:
                            print("\nСписок пользователей:")
                            for i, user in enumerate(users, 1):
                                print(f"{i}. {user.name}")
                    elif action == "5":
                        books = library.get_all_books()
                        if not books:
                            print("Библиотека пуста")
                        else:
                            print("\nВсе книги:")
                            for i, book in enumerate(books, 1):
                                print(f"{i}. {book}")
                    else:
                        print("Неверный выбор!")
            
            elif choice == "2":  # Роль пользователя
                name = input("Введите ваше имя: ").strip()
                user = library.find_user(name)
                if not user:
                    print("Пользователь не найден. Обратитесь к библиотекарю для регистрации.")
                    continue
                
                while True:
                    print("МЕНЮ ПОЛЬЗОВАТЕЛЯ")
                    print("1. Показать доступные книги")
                    print("2. Взять книгу")
                    print("3. Вернуть книгу")
                    print("4. Мои взятые книги")
                    print("0. Выйти из роли")
                    action = input("\nВаш выбор: ").strip()
                    
                    if action == "0":
                        break
                    elif action == "1":
                        books = library.get_available_books()
                        if not books:
                            print("Нет доступных книг")
                        else:
                            print("\nДоступные книги:")
                            for i, book in enumerate(books, 1):
                                print(f"{i}. {book}")
                    elif action == "2":
                        title = input("Название книги: ").strip()
                        author = input("Автор: ").strip()
                        success, msg = library.borrow_book(user, title, author)
                        print(f"{'✅' if success else '❌'} {msg}")
                    elif action == "3":
                        title = input("Название книги: ").strip()
                        author = input("Автор: ").strip()
                        success, msg = library.return_book(user, title, author)
                        print(f"{'✅' if success else '❌'} {msg}")
                    elif action == "4":
                        user.display_info()
                    else:
                        print("Неверный выбор!")
            else:
                print("Неверный выбор роли!")
    
    finally:
        library.save_data()

if __name__ == "__main__":
    main()