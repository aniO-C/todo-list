import os
from datetime import datetime
import json

class TodoList:
    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = self.load_tasks()
        self.categories = ["Работа", "Учеба", "Личное", "Покупки", "Здоровье"]

    def load_tasks(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    tasks = json.load(f)
                    # Для старых файлов добавляем поле pinned если его нет
                    for t in tasks:
                        if 'pinned' not in t:
                            t['pinned'] = False
                    return tasks
            except:
                return []
        return []

    def save_tasks(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def show_menu(self):
        print()
        print("=" * 50)
        print("МОЙ СПИСОК ДЕЛ".center(50))
        print("=" * 50)
        print("1. Посмотреть все задачи")
        print("2. Задачи по категории")
        print("3. Закрепленные задачи")
        print("4. Добавить задачу")
        print("5. Закрепить/открепить")
        print("6. Отметить выполнение")
        print("7. Изменить задачу")
        print("8. Удалить задачу")
        print("9. Поиск задачи")
        print("10. Статистика")
        print("0. Выйти и сохранить")
        print("=" * 50)

    def show_tasks(self, tasks_list=None, show_nums=True):
        if tasks_list is None:
            tasks_list = self.tasks
        
        if not tasks_list:
            print("\nЗадач нет")
            return
        
        print()
        print("-" * 70)
        print("СПИСОК ЗАДАЧ")
        print("-" * 70)
        
        # Сортируем: сначала закрепленные, потом остальные
        sorted_tasks = sorted(tasks_list, key=lambda x: (not x.get('pinned', False), x.get('priority') != 'high', x.get('created_at', '')), reverse=True)
        
        for i, task in enumerate(sorted_tasks, 1):
            if task.get('done', task.get('completed', False)):
                status = "[X]"
            else:
                status = "[ ]"
            
            if task.get('pinned', False):
                pin = "* "
            else:
                pin = "  "
            
            if show_nums:
                print(f"{i:2}. {pin}{status} {task.get('title', task.get('name', 'Без названия'))}")
            else:
                print(f"   {pin}{status} {task.get('title', task.get('name', 'Без названия'))}")
            
            # Описание
            desc = task.get('description', '')
            if desc:
                print(f"      Описание: {desc}")
            
            # Срок
            date_info = task.get('deadline', task.get('date', ''))
            if date_info:
                print(f"      Срок: {date_info}")
            
            # Категория
            cat = task.get('category', 'Без категории')
            print(f"      Категория: {cat}")
            
            print()

    def get_priority_text(self, priority):
        if priority == 'high':
            return 'Высокий'
        elif priority == 'medium':
            return 'Средний'
        elif priority == 'low':
            return 'Низкий'
        else:
            return 'Средний'

    def add_task(self):
        print()
        print("-" * 40)
        print("ДОБАВИТЬ ЗАДАЧУ")
        print("-" * 40)
        
        title = input("Название задачи: ").strip()
        if not title:
            print("Название не может быть пустым")
            return
        
        desc = input("Описание (можно пропустить): ").strip()
        
        print("\nПриоритет:")
        print("1. Высокий")
        print("2. Средний")
        print("3. Низкий")
        
        prio_choice = input("Выбор (1-3): ").strip()
        if prio_choice == '1':
            priority = 'high'
        elif prio_choice == '3':
            priority = 'low'
        else:
            priority = 'medium'
        
        print("\nКатегория:")
        for i, cat in enumerate(self.categories, 1):
            print(f"{i}. {cat}")
        print(f"{len(self.categories)+1}. Своя категория")
        
        try:
            cat_num = int(input("Выбор: ")) - 1
            if 0 <= cat_num < len(self.categories):
                category = self.categories[cat_num]
            else:
                category = input("Введите категорию: ").strip()
        except:
            category = "Другое"
        
        deadline = input("Срок (ДД.ММ.ГГГГ, можно пропустить): ").strip()
        
        # Предлагаем закрепить если высокий приоритет
        pinned = False
        if priority == 'high':
            pin_q = input("Закрепить задачу? (да/нет): ").lower()
            if pin_q in ['да', 'д', 'yes', 'y']:
                pinned = True
        
        task = {
            'title': title,
            'description': desc,
            'priority': priority,
            'category': category,
            'deadline': deadline if deadline else '',
            'done': False,
            'pinned': pinned,
            'created_at': datetime.now().strftime("%d.%m.%Y %H:%M"),
            'completed_at': ''
        }
        
        self.tasks.append(task)
        print(f"\nЗадача '{title}' добавлена")
        if pinned:
            print("Задача закреплена")

    def toggle_pin(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        self.show_tasks()
        
        try:
            task_num = int(input("\nНомер задачи для закрепления/открепления (0 - отмена): "))
            if task_num == 0:
                return
            
            # Находим задачу в отсортированном списке
            sorted_tasks = sorted(self.tasks, key=lambda x: (not x.get('pinned', False), x.get('priority') != 'high', x.get('created_at', '')), reverse=True)
            
            if 1 <= task_num <= len(sorted_tasks):
                task_to_change = sorted_tasks[task_num-1]
                
                # Находим эту задачу в основном списке
                for task in self.tasks:
                    if task.get('title') == task_to_change.get('title') and task.get('created_at') == task_to_change.get('created_at'):
                        if task.get('done', task.get('completed', False)):
                            print("Выполненные задачи нельзя закрепить")
                            return
                        
                        if task.get('pinned', False):
                            task['pinned'] = False
                            print(f"Задача '{task.get('title')}' откреплена")
                        else:
                            task['pinned'] = True
                            print(f"Задача '{task.get('title')}' закреплена")
                        break
            else:
                print("Нет такого номера")
        except:
            print("Ошибка ввода")

    def show_pinned_tasks(self):
        pinned_tasks = []
        for task in self.tasks:
            if task.get('pinned', False):
                pinned_tasks.append(task)
        
        if not pinned_tasks:
            print("\nНет закрепленных задач")
            return
        
        print()
        print("=" * 60)
        print("ЗАКРЕПЛЕННЫЕ ЗАДАЧИ")
        print("=" * 60)
        
        for i, task in enumerate(pinned_tasks, 1):
            if task.get('done', task.get('completed', False)):
                status = "[X]"
            else:
                status = "[ ]"
            
            print(f"{i}. * {status} {task.get('title', task.get('name', 'Без названия'))}")
            
            desc = task.get('description', '')
            if desc:
                print(f"   {desc}")
            
            date_info = task.get('deadline', task.get('date', ''))
            if date_info:
                print(f"   Срок: {date_info}")
            
            print()

    def mark_task(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        self.show_tasks()
        
        try:
            task_num = int(input("\nНомер задачи (0 - отмена): "))
            if task_num == 0:
                return
            
            sorted_tasks = sorted(self.tasks, key=lambda x: (not x.get('pinned', False), x.get('priority') != 'high', x.get('created_at', '')), reverse=True)
            
            if 1 <= task_num <= len(sorted_tasks):
                task_to_mark = sorted_tasks[task_num-1]
                
                for task in self.tasks:
                    if task.get('title') == task_to_mark.get('title') and task.get('created_at') == task_to_mark.get('created_at'):
                        if task.get('done', task.get('completed', False)):
                            unmark = input("Задача выполнена. Снять отметку? (да/нет): ").lower()
                            if unmark in ['да', 'д']:
                                task['done'] = False
                                task['completed'] = False
                                task['completed_at'] = ''
                                print(f"Снята отметка с задачи '{task.get('title')}'")
                                
                                # Можно снова закрепить если нужно
                                if task.get('priority') == 'high':
                                    repin = input("Закрепить задачу? (да/нет): ").lower()
                                    if repin in ['да', 'д']:
                                        task['pinned'] = True
                                        print("Задача закреплена")
                        else:
                            task['done'] = True
                            task['completed'] = True
                            task['completed_at'] = datetime.now().strftime("%d.%m.%Y %H:%M")
                            print(f"Задача '{task.get('title')}' отмечена как выполненная")
                            
                            # Снимаем закрепление с выполненной задачи
                            if task.get('pinned', False):
                                task['pinned'] = False
                                print("Закрепление снято")
                        break
            else:
                print("Нет такого номера")
        except:
            print("Ошибка ввода")

    def edit_task(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        self.show_tasks()
        
        try:
            task_num = int(input("\nНомер задачи для изменения (0 - отмена): "))
            if task_num == 0:
                return
            
            sorted_tasks = sorted(self.tasks, key=lambda x: (not x.get('pinned', False), x.get('priority') != 'high', x.get('created_at', '')), reverse=True)
            
            if 1 <= task_num <= len(sorted_tasks):
                task_to_edit = sorted_tasks[task_num-1]
                
                for task in self.tasks:
                    if task.get('title') == task_to_edit.get('title') and task.get('created_at') == task_to_edit.get('created_at'):
                        print(f"\nИзменение: {task.get('title')}")
                        print("-" * 40)
                        
                        new_title = input(f"Название [{task.get('title')}]: ").strip()
                        if new_title:
                            task['title'] = new_title
                        
                        new_desc = input(f"Описание [{task.get('description', '')}]: ").strip()
                        task['description'] = new_desc
                        
                        print("\nПриоритет:")
                        print(f"1. Высокий {'(текущий)' if task.get('priority') == 'high' else ''}")
                        print(f"2. Средний {'(текущий)' if task.get('priority') == 'medium' else ''}")
                        print(f"3. Низкий {'(текущий)' if task.get('priority') == 'low' else ''}")
                        
                        prio_choice = input("Выбор (1-3, Enter - оставить): ").strip()
                        if prio_choice == '1':
                            task['priority'] = 'high'
                        elif prio_choice == '3':
                            task['priority'] = 'low'
                        elif prio_choice == '2':
                            task['priority'] = 'medium'
                        
                        new_date = input(f"Срок [{task.get('deadline', '')}]: ").strip()
                        if new_date:
                            task['deadline'] = new_date
                        elif new_date == '' and task.get('deadline'):
                            task['deadline'] = ''
                        
                        print("\nЗадача изменена")
                        break
            else:
                print("Нет такого номера")
        except:
            print("Ошибка ввода")

    def delete_task(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        self.show_tasks()
        
        try:
            task_num = int(input("\nНомер задачи для удаления (0 - отмена): "))
            if task_num == 0:
                return
            
            sorted_tasks = sorted(self.tasks, key=lambda x: (not x.get('pinned', False), x.get('priority') != 'high', x.get('created_at', '')), reverse=True)
            
            if 1 <= task_num <= len(sorted_tasks):
                task_to_delete = sorted_tasks[task_num-1]
                
                confirm = input(f"Удалить задачу '{task_to_delete.get('title')}'? (да/нет): ").lower()
                if confirm in ['да', 'д']:
                    for i, task in enumerate(self.tasks):
                        if task.get('title') == task_to_delete.get('title') and task.get('created_at') == task_to_delete.get('created_at'):
                            del self.tasks[i]
                            print("Задача удалена")
                            break
                else:
                    print("Отменено")
            else:
                print("Нет такого номера")
        except:
            print("Ошибка ввода")

    def show_by_category(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        # Получаем все категории
        all_cats = []
        for task in self.tasks:
            cat = task.get('category', 'Без категории')
            if cat not in all_cats:
                all_cats.append(cat)
        
        print("\nКатегории:")
        for i, cat in enumerate(all_cats, 1):
            count = sum(1 for t in self.tasks if t.get('category') == cat)
            print(f"{i}. {cat} ({count})")
        
        try:
            cat_num = int(input("\nВыберите категорию: ")) - 1
            if 0 <= cat_num < len(all_cats):
                selected_cat = all_cats[cat_num]
                
                cat_tasks = []
                for task in self.tasks:
                    if task.get('category') == selected_cat:
                        cat_tasks.append(task)
                
                if cat_tasks:
                    print(f"\nЗадачи в категории '{selected_cat}':")
                    self.show_tasks(cat_tasks, show_nums=False)
                else:
                    print(f"В категории '{selected_cat}' нет задач")
            else:
                print("Нет такой категории")
        except:
            print("Ошибка ввода")

    def search_tasks(self):
        if not self.tasks:
            print("\nНет задач")
            return
        
        print("\nПоиск задачи")
        print("-" * 30)
        
        search_text = input("Введите текст для поиска: ").lower().strip()
        if not search_text:
            print("Нужно ввести текст")
            return
        
        found = []
        for task in self.tasks:
            # Ищем в названии
            if search_text in task.get('title', '').lower():
                found.append(task)
                continue
            
            # Ищем в описании
            if search_text in task.get('description', '').lower():
                found.append(task)
                continue
            
            # Ищем в категории
            if search_text in task.get('category', '').lower():
                found.append(task)
                continue
        
        if found:
            print(f"\nНайдено задач: {len(found)}")
            self.show_tasks(found, show_nums=False)
            
            # Статистика по найденным
            pinned_count = sum(1 for t in found if t.get('pinned', False))
            done_count = sum(1 for t in found if t.get('done', t.get('completed', False)))
            
            if pinned_count > 0:
                print(f"Из них закреплено: {pinned_count}")
            if done_count > 0:
                print(f"Из них выполнено: {done_count}")
        else:
            print("Ничего не найдено")

    def show_stats(self):
        if not self.tasks:
            print("\nНет задач для статистики")
            return
        
        total = len(self.tasks)
        done = 0
        pinned = 0
        with_deadline = 0
        
        for task in self.tasks:
            if task.get('done', task.get('completed', False)):
                done += 1
            if task.get('pinned', False):
                pinned += 1
            if task.get('deadline', task.get('date', '')):
                with_deadline += 1
        
        print()
        print("=" * 40)
        print("СТАТИСТИКА")
        print("=" * 40)
        print(f"Всего задач: {total}")
        print(f"Выполнено: {done}")
        print(f"Осталось: {total - done}")
        print(f"Закреплено: {pinned}")
        print(f"Со сроком: {with_deadline}")
        
        # Процент выполнения
        if total > 0:
            percent = (done / total) * 100
            print(f"Прогресс: {percent:.0f}%")
            
            # Простой прогресс-бар
            bar_len = 20
            filled = int(percent / 100 * bar_len)
            bar = "#" * filled + "." * (bar_len - filled)
            print(f"[{bar}]")
        
        # По категориям
        print("\nПо категориям:")
        cat_stats = {}
        for task in self.tasks:
            cat = task.get('category', 'Без категории')
            if cat not in cat_stats:
                cat_stats[cat] = {'total': 0, 'done': 0, 'pinned': 0}
            
            cat_stats[cat]['total'] += 1
            if task.get('done', task.get('completed', False)):
                cat_stats[cat]['done'] += 1
            if task.get('pinned', False):
                cat_stats[cat]['pinned'] += 1
        
        for cat, stats in cat_stats.items():
            print(f"  {cat}: {stats['total']} задач, {stats['done']} выполнено, {stats['pinned']} закреплено")

    def run(self):
        print()
        print("*" * 60)
        print("ПРОГРАММА ДЛЯ УЧЕТА ЗАДАЧ".center(60))
        print("*" * 60)
        print(f"Загружено задач: {len(self.tasks)}")
        
        if self.tasks:
            pinned = sum(1 for t in self.tasks if t.get('pinned', False))
            if pinned > 0:
                print(f"Закрепленных: {pinned}")
        
        while True:
            self.show_menu()
            
            try:
                choice = input("\nВыберите действие: ").strip()
            except:
                continue
            
            if choice == '0':
                self.save_tasks()
                print("\nДанные сохранены. Выход.")
                break
            
            elif choice == '1':
                self.show_tasks()
            
            elif choice == '2':
                self.show_by_category()
            
            elif choice == '3':
                self.show_pinned_tasks()
            
            elif choice == '4':
                self.add_task()
            
            elif choice == '5':
                self.toggle_pin()
            
            elif choice == '6':
                self.mark_task()
            
            elif choice == '7':
                self.edit_task()
            
            elif choice == '8':
                self.delete_task()
            
            elif choice == '9':
                self.search_tasks()
            
            elif choice == '10':
                self.show_stats()
            
            else:
                print("Неизвестная команда")

def main():
    app = TodoList()
    app.run()

if __name__ == "__main__":
    main()