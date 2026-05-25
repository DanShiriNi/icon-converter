import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image
import os
from tkinter import filedialog, messagebox
import sys


def resource_path(relative_path):
    """Возвращает правильный путь к файлу (работает и при разработке, и в собранном .exe)"""
    try:
        # Временная папка, куда Nuitka распаковывает файлы
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Пример использования
icon_path = resource_path("icon.ico")


# Создаем класс окна с поддержкой Drag-and-Drop
class DragDropWindow(TkinterDnD.DnDWrapper, ctk.CTk):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.TkdndVersion = TkinterDnD._require(self)
        
        # Центрируем окно после создания
        self.center_window()

    def center_window(self):
        """Центрирует окно на экране"""
        self.update_idletasks()
        width = 550
        height = 400
        
        # Получаем размеры экрана
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Вычисляем координаты для центра
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # Устанавливаем позицию окна
        self.geometry(f"{width}x{height}+{x}+{y}")

# Функция конвертации изображения в ICO
def convert_to_ico(image_path, output_path, sizes=[(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)]):
    """
    Конвертирует изображение в ICO файл с несколькими размерами
    """
    try:
        with Image.open(image_path) as img:
            # Конвертируем в RGBA если нужно (для прозрачности)
            if img.mode not in ('RGBA', 'RGB'):
                img = img.convert('RGB')
            
            # Сохраняем как ICO с разными размерами
            img.save(output_path, format='ICO', sizes=sizes)
            return True
    except Exception as e:
        return False

# Обработчик Drag-and-Drop
def on_file_drop(event):
    # Очищаем путь от фигурных скобок
    file_path = event.data.strip('{}')
    
    # Если брошено несколько файлов - берем первый
    if ' ' in file_path and not os.path.exists(file_path):
        file_path = file_path.split(' ')[0]
    
    # Проверяем поддерживаемые форматы
    supported_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')
    if not file_path.lower().endswith(supported_formats):
        messagebox.showerror("Ошибка", f"Неподдерживаемый формат!\nПоддерживаемые: {', '.join(supported_formats)}")
        return
    
    # Показываем имя файла
    file_name = os.path.basename(file_path)
    info_label.configure(text=f"Файл загружен:\n{file_name}\n\nКонвертация...", text_color="yellow")
    root.update()
    
    # Диалог сохранения
    initial_file = icon_path
    output_path = filedialog.asksaveasfilename(
        title="Сохранить иконку как...",
        defaultextension=".ico",
        initialfile=initial_file,
        filetypes=[("ICO файлы", "*.ico"), ("Все файлы", "*.*")]
    )
    
    if output_path:
        # Конвертируем
        success = convert_to_ico(file_path, output_path)
        
        if success:
            info_label.configure(
                text=f"✅ Успешно!\n{os.path.basename(file_path)} → {os.path.basename(output_path)}\n\nПеретащите новый файл",
                text_color="green"
            )
            messagebox.showinfo("Готово", f"Иконка сохранена:\n{output_path}")
        else:
            info_label.configure(
                text=f"❌ Ошибка конвертации!\nФайл: {file_name}\n\nПопробуйте другой файл",
                text_color="red"
            )
            messagebox.showerror("Ошибка", "Не удалось конвертировать изображение!")
    else:
        info_label.configure(
            text=f"Конвертация отменена\nФайл: {file_name}\n\nПеретащите файл сюда",
            text_color="gray"
        )

# Обработчик клика (для выбора файла через диалог)
def on_area_click(event=None):
    file_path = filedialog.askopenfilename(
        title="Выберите изображение",
        filetypes=[
            ("Изображения", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
            ("Все файлы", "*.*")
        ]
    )
    
    if file_path:
        # Эмулируем Drop событие
        class MockEvent:
            data = file_path
        on_file_drop(MockEvent())

# --- Создание GUI ---
root = DragDropWindow()
root.title("Image to ICO Converter")
root.geometry("550x400")
root.minsize(400, 300)

# Настройка темы
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

root.iconbitmap(icon_path)

# Главный фрейм
main_frame = ctk.CTkFrame(root)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

# Заголовок
title_label = ctk.CTkLabel(
    main_frame,
    text="Конвертер изображений в ICO",
    font=ctk.CTkFont(size=20, weight="bold")
)
title_label.pack(pady=(10, 5))

# Область Drag-and-Drop
info_label = ctk.CTkLabel(
    main_frame,
    text="Перетащите изображение сюда\n\nПоддерживаемые форматы:\nPNG, JPG, JPEG, BMP, GIF, WebP",
    font=ctk.CTkFont(size=14),
    corner_radius=15,
    fg_color=("gray80", "gray20"),
    width=450,
    height=200,
    justify="center"
)
info_label.pack(pady=20, padx=20, fill="both", expand=True)

# Регистрация Drag-and-Drop
info_label.drop_target_register(DND_FILES)
info_label.dnd_bind('<<Drop>>', on_file_drop)

# Клик для выбора файла
info_label.bind('<Button-1>', on_area_click)

# Запуск приложения
root.mainloop()