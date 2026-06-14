import flet as ft
import time
import sqlite3 as sql

connect = sql.connect('databases.db', check_same_thread=False)


# دوال التنقلات بين صفحات التطبيق
def splash(page:ft.Page):
    page.clean()
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    
    page.add(ft.Text('...جاري التحميل',
                  color=ft.Colors.BLUE,
                  size=18,
                  weight=ft.FontWeight.BOLD),
                 ft.Text(''),
                 ft.ProgressRing(width=50,
                 height=50,
                 color=ft.Colors.BLUE))
    page.update()
    time.sleep(1)

def navigate_to_show(page: ft.Page, student):
    page.appbar = None
    splash(page)
    page.clean()
    show(page,student)

def navigate_to_add_table(page: ft.Page, student):
    page.appbar = None
    splash(page)
    page.clean()
    add_data(page, student)

def navigate_to_add_new_user(page: ft.Page, student):
    page.appbar = None
    splash(page)
    page.clean()
    register(page, student)

def navigate_to_login(page: ft.Page):
    page.appbar = None
    splash(page)
    page.clean()
    main(page)

def navigate_to_edit_tables(page: ft.Page, student):
    page.appbar = None
    splash(page)
    page.clean()
    edit_tables(page, student)


def create_database():
    cursor = connect.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS teachers(id INTEGER PRIMARY KEY, name TEXT, password TEXT);')
    cursor.execute('CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT, password TEXT, class TEXT);')
    cursor.execute('CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY AUTOINCREMENT, class TEXT, week INTEGER, day INTEGER, matrial TEXT, material_number  INTEGER);')
    cursor.execute('REPLACE INTO teachers(id, name, password) VALUES(?,?,?)',(0,'سيدرا','11'))
    connect.commit()
    cursor.close()

create_database()


def add_table(data):
    cursor = connect.cursor()
    class_ = data.get('class_')
    weak = data.get('weak')
    day = data.get('day')
    matrials = data.get('matrials')
    for index,matrial in enumerate(matrials,start=1):
        cursor.execute('INSERT INTO classes(class, week, day, matrial, material_number ) VALUES(?,?,?,?,?)',(class_, weak, day,matrial, index))
    connect.commit()
    cursor.close()
    return {'responce':True}


def update_table(data):
    cursor = connect.cursor()
    class_id = data.get('id')
    class_ = data.get('class_')
    week = data.get('week')
    day = data.get('day')
    matrial = data.get('matrial')
    material_number = data.get('material_number')
    
    cursor.execute('UPDATE classes SET class=?, week=?, day=?, matrial=?, material_number=? WHERE id=?', 
                  (class_, week, day, matrial, material_number, class_id))
    connect.commit()
    cursor.close()
    return {'response': True}


def delete_table(data):
    cursor = connect.cursor()
    class_ = data.get('class_')
    week = data.get('week')
    day = data.get('day')
    matrial = data.get('matrial')
    material_number = data.get('material_number')
    
    cursor.execute('DELETE FROM classes WHERE class=? AND week=? AND day=? AND matrial=? AND material_number=?', 
                  (class_, week, day, matrial, material_number))
    connect.commit()
    cursor.close()
    return {'response': True}


def new_user(data):
    '''دالة أضافة مستخدمين جداد 
    user_id: هو رقم الذي من خلاله يستطيع التلميذ او الأستاذ تسجيل الدخول
    name: هذا الحقل يكون فيه اسم الشخص
    password: هذا الحقل يحتوي على الرمز الخاص بالمستخدم
    student: True اذا كان المستخدم طالب نضع True واذا كان استاذ نضع False
    class_: هذا هو رقم الفصل الخاص بالطالب مثلا الصف الأول يكون 1 الثاني 2 وما الى ذلك'''
    user_id = data.get('user_id')
    username = data.get('name') or data.get('username')
    password = data.get('password')
    student = data.get('student')
    class_ = data.get('class')
    cursor = connect.cursor()
    try:
        if student:
            cursor.execute('INSERT INTO students(id, name, password, class) VALUES(?,?,?,?)',(user_id, username, password, class_))
        else:
            cursor.execute('INSERT INTO teachers(id, name, password) VALUES(?,?,?)',(user_id, username, password))
        connect.commit()
        message = {'response':'User added successfully'}
    except sql.IntegrityError:
        message = {'response':'This ID is reserved please try another id'}
    cursor.close()
    return message


def login_(data):
    cursor = connect.cursor()
    user_id = data.get('id')
    password = data.get('password')
    cursor = connect.cursor()
    data = cursor.execute('SELECT name, class FROM students WHERE id=? AND password=?', (user_id, password)).fetchone()
    is_student = True
    if data == None:
        data = cursor.execute('SELECT name FROM teachers WHERE id=? AND password=?', (user_id, password)).fetchone()
        is_student = False
    cursor.close()
    if data == None:
        return {'login':False}
    else:
        if is_student:
            class_ = data[1]
        else:
            class_ = None
        return {'is student':is_student, 'login':True,'class':class_, 'name':data[0]}


def show_table(data):
    table = data.get('table')
    cursor = connect.cursor()
    if table != None:
        cursor.execute('SELECT * FROM classes WHERE class = ? ORDER BY week ASC, day ASC, material_number ASC', (table,))
    else:
        cursor.execute('SELECT * FROM classes ORDER BY week ASC, day ASC, material_number ASC')
    return {'table':cursor.fetchall()}


def get_all_classes():
    cursor = connect.cursor()
    cursor.execute('SELECT DISTINCT class FROM classes ORDER BY class')
    classes = [row[0] for row in cursor.fetchall()]
    cursor.close()
    return classes


def get_table_by_id(class_id):
    cursor = connect.cursor()
    cursor.execute('SELECT * FROM classes WHERE id = ?', (class_id,))
    result = cursor.fetchone()
    cursor.close()
    return result


def edit_tables(page: ft.Page, student):
    # إعدادات الصفحة
    page.title = "نظام تعديل الجداول الدراسية"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f0f2f5"
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # متغيرات التصميم
    primary_color = "#4f46e5"
    warning_color = "#f59e0b"
    success_color = "#10b981"
    error_color = "#ef4444"
    text_color = "#374151"

    items = [
        ft.PopupMenuItem('الصفحة الرئيسية', on_click=lambda e: navigate_to_show(page, student)),
        ft.PopupMenuItem('تسجيل خروج', on_click=lambda e: navigate_to_login(page)),
    ]
    if student == None:
        items.insert(1, ft.PopupMenuItem('أضافة مستخدم جديد', on_click=lambda e: navigate_to_add_new_user(page, student)))
        items.insert(2, ft.PopupMenuItem('أضافة جدول جديد', on_click=lambda e: navigate_to_add_table(page, student)))
        items.insert(3, ft.PopupMenuItem('تعديل الجداول', on_click=lambda e: navigate_to_edit_tables(page, student)))
    
    actions = [
        ft.PopupMenuButton(items=items, icon_color=ft.Colors.BLACK)
    ]
    
    page.appbar = ft.AppBar(
        title=ft.Text('Smart Class', color=ft.Colors.WHITE),
        shadow_color=ft.Colors.BLUE_ACCENT,
        center_title=True,
        bgcolor='#134f68',
        actions=actions
    )

    # عناصر الواجهة
    class_filter = ft.Dropdown(
        label="🔍 تصفية حسب الصف",
        width=300,
        options=[ft.dropdown.Option("الكل")] + [ft.dropdown.Option(cls) for cls in get_all_classes()],
        value="الكل",
        border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=10,
    )

    progress_ring = ft.ProgressRing(visible=False, width=20, height=20, stroke_width=2)

    # حاوية لعرض الجداول
    tables_container = ft.Column(scroll=ft.ScrollMode.ADAPTIVE, expand=True, spacing=15)

    # حاوية لعرض النتائج
    result_container = ft.Container(
        content=ft.Text("", size=16, text_align=ft.TextAlign.CENTER),
        padding=15,
        border_radius=10,
        visible=False,
    )

    # دالة لتحميل الجداول
    def load_tables(e=None):
        progress_ring.visible = True
        load_button.disabled = True
        load_button.text = "جاري التحميل..."
        tables_container.controls.clear()
        page.update()

        try:
            # جلب البيانات
            filter_class = class_filter.value if class_filter.value != "الكل" else None
            response = show_table({'table': filter_class})
            tables_data = response['table']

            if tables_data:
                for index, table in enumerate(tables_data):
                    # الأعمدة: class, week, day, matrial, material_number
                    class_name, week, day, subject, material_number = table
                    
                    # إنشاء بطاقة الجدول
                    table_card = ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                # رأس البطاقة
                                ft.Container(
                                    content=ft.Row([
                                        ft.Icon(ft.Icons.TABLE_CHART, color="white", size=24),
                                        ft.Text(f"الصف: {class_name}", size=18, weight=ft.FontWeight.W_600, color="white"),
                                        ft.Text(f"الأسبوع: {week}", size=16, color="white"),
                                        ft.Text(f"اليوم: {day}", size=16, color="white"),
                                    ], spacing=20),
                                    padding=15,
                                    bgcolor=primary_color,
                                    border_radius=ft.border_radius.only(top_left=12, top_right=12),
                                ),
                                # محتوى البطاقة
                                ft.Container(
                                    content=ft.Column([
                                        ft.Row([
                                            ft.Text(f"المادة: {subject}", size=16, weight=ft.FontWeight.W_500, expand=True),
                                            ft.Text(f"الترتيب: {material_number}", size=16, color=text_color),
                                        ]),
                                        ft.Row([
                                            # زر التعديل
                                            ft.ElevatedButton(
                                                content=ft.Row([
                                                    ft.Icon(ft.Icons.EDIT, size=18),
                                                    ft.Text("تعديل", size=14),
                                                ]),
                                                on_click=lambda e, c=class_name, w=week, d=day, s=subject, m=material_number: 
                                                         edit_table(c, w, d, s, m),
                                                style=ft.ButtonStyle(
                                                    color="white",
                                                    bgcolor=warning_color,
                                                    shape=ft.RoundedRectangleBorder(radius=8),
                                                ),
                                                height=40,
                                            ),
                                            # زر الحذف
                                            ft.ElevatedButton(
                                                content=ft.Row([
                                                    ft.Icon(ft.Icons.DELETE, size=18),
                                                    ft.Text("حذف", size=14),
                                                ]),
                                                on_click=lambda e, c=class_name, w=week, d=day, s=subject, m=material_number: 
                                                         delete_table_confirmation(c, w, d, s, m),
                                                style=ft.ButtonStyle(
                                                    color="white",
                                                    bgcolor=error_color,
                                                    shape=ft.RoundedRectangleBorder(radius=8),
                                                ),
                                                height=40,
                                            ),
                                        ], alignment=ft.MainAxisAlignment.END, spacing=10),
                                    ], spacing=15),
                                    padding=20,
                                ),
                            ], spacing=0),
                            margin=10,
                            border_radius=12,
                        ),
                        elevation=5,
                    )
                    
                    tables_container.controls.append(table_card)
            else:
                tables_container.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.TABLE_ROWS, size=64, color=text_color, opacity=0.5),
                            ft.Text("لا توجد جداول لعرضها", size=18, color=text_color),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                        padding=40,
                        alignment=ft.alignment.center,
                    )
                )

        except Exception as ex:
            tables_container.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.ERROR_OUTLINE, size=64, color=error_color),
                        ft.Text(f"خطأ في تحميل البيانات: {str(ex)}", size=16, color=error_color),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                    padding=40,
                    alignment=ft.alignment.center,
                )
            )

        # إعادة تعيين الزر
        progress_ring.visible = False
        load_button.disabled = False
        load_button.text = "تحديث الجداول"
        page.update()

    # دالة تأكيد الحذف
    def delete_table_confirmation(class_name, week, day, subject, material_number):
        def confirm_delete(e):
            try:
                result = delete_table({
                    'class_': class_name,
                    'week': week,
                    'day': day,
                    'matrial': subject,
                    'material_number': material_number
                })
                if result['response']:
                    show_result("✅ تم حذف الجدول بنجاح", success_color)
                    load_tables()
                else:
                    show_result("❌ فشل في حذف الجدول", error_color)
            except Exception as ex:
                show_result(f"❌ حدث خطأ أثناء الحذف: {str(ex)}", error_color)
            page.close(dialog)

        def cancel_delete(e):
            page.close(dialog)

        dialog = ft.AlertDialog(
            title=ft.Text("تأكيد الحذف"),
            content=ft.Column([
                ft.Text("هل أنت متأكد من أنك تريد حذف هذا الجدول؟", size=16),
                ft.Container(
                    content=ft.Column([
                        ft.Row([ft.Text("الصف:", weight=ft.FontWeight.BOLD), ft.Text(class_name)]),
                        ft.Row([ft.Text("الأسبوع:", weight=ft.FontWeight.BOLD), ft.Text(str(week))]),
                        ft.Row([ft.Text("اليوم:", weight=ft.FontWeight.BOLD), ft.Text(str(day))]),
                        ft.Row([ft.Text("المادة:", weight=ft.FontWeight.BOLD), ft.Text(subject)]),
                        ft.Row([ft.Text("الترتيب:", weight=ft.FontWeight.BOLD), ft.Text(str(material_number))]),
                    ], spacing=5),
                    padding=10,
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=8,
                )
            ], spacing=15),
            actions=[
                ft.TextButton("إلغاء", on_click=cancel_delete),
                ft.TextButton("حذف", on_click=confirm_delete),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        page.open(dialog)

    # دالة التعديل (نفس الكود السابق)
    def edit_table(class_name, week, day, subject, material_number):
        # حقول التعديل
        edit_class_field = ft.TextField(
            label="🏫 الصف",
            value=class_name,
            width=350,
            height=55,
            border_color=primary_color,
            text_size=16,
            content_padding=15,
            border_radius=10,
            filled=True,
            fill_color="white",
        )
        
        edit_week_field = ft.TextField(
            label="📅 رقم الأسبوع",
            value=str(week),
            width=350,
            height=55,
            keyboard_type=ft.KeyboardType.NUMBER,
            border_color=primary_color,
            text_size=16,
            content_padding=15,
            border_radius=10,
            filled=True,
            fill_color="white",
        )
        
        edit_day_field = ft.Dropdown(
            label="📝 اليوم الدراسي",
            value=str(day),
            width=350,
            border_color=primary_color,
            text_size=16,
            content_padding=15,
            border_radius=10,
            filled=True,
            fill_color="white",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 7)],
        )
        
        edit_subject_field = ft.TextField(
            label="📚 المادة",
            value=subject,
            width=350,
            height=55,
            border_color=primary_color,
            text_size=16,
            content_padding=15,
            border_radius=10,
            filled=True,
            fill_color="white",
        )
        
        edit_order_field = ft.TextField(
            label="🔢 ترتيب المادة",
            value=str(material_number),
            width=350,
            height=55,
            keyboard_type=ft.KeyboardType.NUMBER,
            border_color=primary_color,
            text_size=16,
            content_padding=15,
            border_radius=10,
            filled=True,
            fill_color="white",
        )


        def save_edit(e):
            try:
                # التحقق من الحقول المطلوبة
                if not all([edit_class_field.value, edit_week_field.value, edit_day_field.value, 
                           edit_subject_field.value, edit_order_field.value]):
                    show_result("❌ يرجى ملء جميع الحقول المطلوبة", error_color)
                    return

                # بيانات التعديل
                new_data = {
                    'class_': edit_class_field.value,
                    'week': int(edit_week_field.value),
                    'day': edit_day_field.value,
                    'matrial': edit_subject_field.value,
                    'material_number': int(edit_order_field.value)
                }

                # البيانات الأصلية لتحديد السجل
                old_data = {
                    'class_': class_name,
                    'week': week,
                    'day': day,
                    'matrial': subject,
                    'material_number': material_number
                }

                # أولاً نحذف السجل القديم ثم نضيف الجديد
                delete_table(old_data)
                result = add_table({'class_': new_data['class_'], 
                                  'weak': new_data['week'], 
                                  'day': new_data['day'], 
                                  'matrials': [new_data['matrial']]})

                if result['responce']:
                    show_result("✅ تم تعديل الجدول بنجاح", success_color)
                    load_tables()
                    page.close(dialog)
                else:
                    show_result("❌ فشل في تعديل الجدول", error_color)
            except ValueError:
                show_result("❌ يرجى إدخال أرقام صحيحة في الحقول الرقمية", error_color)
            except Exception as ex:
                show_result(f"❌ حدث خطأ: {str(ex)}", error_color)
        
        def cancel_edit(e):
            page.close(dialog)

        # مؤشر التحميل للتعديل
        edit_progress_ring = ft.ProgressRing(visible=False, width=18, height=18, stroke_width=2)

        # زر الحفظ مع مؤشر التحميل
        save_button = ft.ElevatedButton(
            content=ft.Row([
                ft.Text("حفظ التعديلات", size=14, weight=ft.FontWeight.W_600),
                edit_progress_ring,
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=8),
            on_click=save_edit,
            style=ft.ButtonStyle(
                color="white",
                bgcolor=success_color,
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            height=45,
        )

        dialog = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.EDIT, color=primary_color),
                ft.Text("تعديل الجدول الدراسي", size=20, weight=ft.FontWeight.W_600),
            ], spacing=10),
            content=ft.Container(
                content=ft.Column([
                    ft.Text(f"تعديل جدول الصف: {class_name}", size=16, color=text_color, weight=ft.FontWeight.W_500),
                    ft.Divider(height=10),
                    edit_class_field,
                    edit_week_field,
                    edit_day_field,
                    edit_subject_field,
                    edit_order_field,
                ], spacing=15, height=400, scroll=ft.ScrollMode.ADAPTIVE),
                width=400,
            ),
            actions=[
                ft.TextButton("إلغاء", on_click=cancel_edit),
                save_button,
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        page.open(dialog)


    def show_result(message, color):
        result_container.content = ft.Text(message, size=16, text_align=ft.TextAlign.CENTER, color=color)
        result_container.bgcolor = f"{color}15"
        result_container.visible = True
        page.update()

        # إخفاء الرسالة بعد 3 ثواني
        def hide_message():
            time.sleep(3)
            result_container.visible = False
            page.update()
        
        import threading
        threading.Thread(target=hide_message, daemon=True).start()

    # زر تحميل الجداول
    load_button = ft.ElevatedButton(
        content=ft.Row([
            ft.Text("تحديث الجداول", size=16, weight=ft.FontWeight.W_600),
            progress_ring,
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=10),
        on_click=load_tables,
        width=200,
        height=50,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=primary_color,
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )

    # زر التصفية
    filter_button = ft.ElevatedButton(
        content=ft.Row([
            ft.Icon(ft.Icons.FILTER_ALT, size=18),
            ft.Text("تصفية", size=16),
        ]),
        on_click=load_tables,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=warning_color,
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
        height=45,
    )

    # المحتوى الرئيسي
    main_content = ft.Column([
        # رأس الصفحة
        ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.EDIT_DOCUMENT, size=32, color="white"),
                    ft.Text("تعديل الجداول الدراسية", size=24, weight=ft.FontWeight.W_700, color="white"),
                ], alignment=ft.MainAxisAlignment.CENTER, spacing=15),
                ft.Text("قم بتعديل الجداول الدراسية حسب الحاجة", size=16, color="white", opacity=0.9),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=30,
            bgcolor=primary_color,
        ),
        
        # أدوات التحكم
        ft.Container(
            content=ft.Row([
                class_filter,
                filter_button,
                load_button,
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=20),
            padding=20,
            bgcolor="white",
            margin=ft.margin.only(bottom=10),
            border_radius=10,
        ),
        
        # نتائج العملية
        result_container,
        
        # قائمة الجداول
        ft.Container(
            content=tables_container,
            padding=20,
            expand=True,
        ),
    ], spacing=0, expand=True)

    # إضافة المحتوى للصفحة
    page.add(ft.SafeArea(main_content))
    
    # تحميل الجداول تلقائياً
    load_tables()


# تحديث الدوال الأخرى لإضافة عنصر التعديل في القوائم
def add_data(page: ft.Page, student):
    # إعدادات الصفحة
    page.title = "نظام إضافة الجدول الدراسي"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f0f2f5"
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # متغيرات التصميم
    primary_color = "#4f46e5"
    success_color = "#10b981"
    error_color = "#ef4444"
    text_color = "#374151"


    items = [
        ft.PopupMenuItem('الصفحة الرئيسية', on_click=lambda e: navigate_to_show(page, student)),
        ft.PopupMenuItem('تسجيل خروج', on_click=lambda e: navigate_to_login(page)),
    ]
    if student == None:
        items.insert(1, ft.PopupMenuItem('أضافة مستخدم جديد', on_click=lambda e: navigate_to_add_new_user(page, student)))
        items.insert(2, ft.PopupMenuItem('أضافة جدول جديد', on_click=lambda e: navigate_to_add_table(page, student)))
        items.insert(3, ft.PopupMenuItem('تعديل الجداول', on_click=lambda e: navigate_to_edit_tables(page, student)))
    
    actions = [
        ft.PopupMenuButton(items=items, icon_color=ft.Colors.BLACK)
    ]
    
    page.appbar = ft.AppBar(
        title=ft.Text('Smart Class', color=ft.Colors.WHITE),
        shadow_color=ft.Colors.BLUE_ACCENT,
        center_title=True,
        bgcolor='#134f68',
        actions=actions
    )# دالة لحساب الأبعاد المتجاوبة
    def get_card_width():
        page_width = page.width
        if page_width < 400:
            return page_width - 20  # هامش صغير جداً للهواتف
        elif page_width < 600:
            return page_width - 40
        elif page_width < 768:
            return 500
        else:
            return 550

    def get_field_width():
        card_width = get_card_width()
        # الحقول تأخذ 90% من عرض البطاقة مع حد أقصى 400
        return min(400, int(card_width * 0.9))

    def get_font_size():
        page_width = page.width
        if page_width < 400:
            return 14  # خط أصغر للهواتف الصغيرة
        elif page_width < 600:
            return 15
        else:
            return 16

    def get_padding():
        page_width = page.width
        if page_width < 400:
            return 15  # حشوة أقل للهواتف الصغيرة
        elif page_width < 600:
            return 20
        else:
            return 25

    # عناصر الواجهة
    class_field = ft.TextField(
        label="🏫 الصف",
        width=get_field_width(),
        height=55,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=get_font_size(),
        content_padding=get_padding(),
        border_radius=10,
        filled=True,
        fill_color="white",
    )
    
    week_field = ft.TextField(
        label="📅 رقم الأسبوع",
        width=get_field_width(),
        height=55,
        keyboard_type=ft.KeyboardType.NUMBER,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=get_font_size(),
        content_padding=get_padding(),
        border_radius=10,
        filled=True,
        fill_color="white",
    )
    
    day_field = ft.Dropdown(
        label="📝 اليوم الدراسي",
        width=get_field_width(),
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=get_font_size(),
        content_padding=get_padding(),
        border_radius=10,
        filled=True,
        fill_color="white",
        options=[
            ft.dropdown.Option("1"),
            ft.dropdown.Option("2"),
            ft.dropdown.Option("3"),
            ft.dropdown.Option("4"),
            ft.dropdown.Option("5"),
            ft.dropdown.Option("6"),
        ],
    )

    # قائمة المواد
    materials_fields = []
    materials_container = ft.Column(spacing=12)

    def add_material_field():
        material_field = ft.TextField(
            label=f"📚 المادة {len(materials_fields) + 1}",
            width=get_field_width(),
            height=55,
            border_color=primary_color,
            focused_border_color=primary_color,
            text_size=get_font_size(),
            content_padding=get_padding(),
            border_radius=10,
            filled=True,
            fill_color="white",
        )
        materials_fields.append(material_field)
        materials_container.controls.append(material_field)
        page.update()

    # إضافة 4 حقول مواد افتراضية
    for i in range(4):
        add_material_field()

    # زر إضافة مادة إضافية
    add_material_button = ft.ElevatedButton(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.ADD, size=18),
                ft.Text("إضافة مادة أخرى", size=get_font_size() - 1),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        on_click=lambda e: add_material_field(),
        width=get_field_width(),
        height=45,
        style=ft.ButtonStyle(
            color=primary_color,
            bgcolor=ft.Colors.with_opacity(0.1, primary_color),
            elevation=1,
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )

    result_container = ft.Container(
        content=ft.Text(
            "املأ بيانات الجدول الدراسي",
            size=get_font_size(),
            text_align=ft.TextAlign.CENTER,
            color=text_color,
        ),
        padding=get_padding(),
        border_radius=10,
        bgcolor="white",
        visible=True,
    )

    # مؤشر التحميل
    progress_ring = ft.ProgressRing(visible=False, width=18, height=18, stroke_width=2)

    # دالة إرسال البيانات
    def submit_data(e):
        # تفعيل مؤشر التحميل
        progress_ring.visible = True
        submit_button.disabled = True
        submit_button.text = "جاري إضافة الجدول..."
        page.update()
        
        try:
            # التحقق من الحقول المطلوبة
            if not all([class_field.value, week_field.value, day_field.value]):
                show_result("❌ يرجى ملء جميع الحقول المطلوبة", error_color)
                return

            # جمع المواد
            materials = []
            for field in materials_fields:
                if field.value and field.value.strip():  # إضافة فقط المواد غير الفارغة
                    materials.append(field.value.strip())
            
            if not materials:
                show_result("❌ يرجى إدخال المواد الدراسية", error_color)
                return

            # تحضير البيانات
            data = {
                'class_': class_field.value,
                'weak': int(week_field.value),
                'day': day_field.value,
                'matrials': materials
            }
            
            # إرسال الطلب
            try:
                response = add_table(data)['responce']
            except:
                response = False        
            # عرض النتيجة
            if response:
                show_result(f"✅ رائع تم اضافة الجدول الجديد بنجاح", success_color)
            
            else:
                show_result(f"لااا لقد ضهرت مشكلة ولم يتم اضافة الجدول", ft.Colors.RED)

            # تفريغ الحقول بعد الإرسال الناجح
            reset_form()
            
        except ValueError:
            show_result("❌ يرجى إدخال أرقام صحيحة في الحقول الرقمية", error_color)
        except Exception as ex:
            show_result(f"❌ حدث خطأ: {str(ex)}", error_color)
    
    def show_result(message, color):
        result_container.content = ft.Text(
            message,
            size=get_font_size(),
            text_align=ft.TextAlign.CENTER,
            color=color,
            weight=ft.FontWeight.W_600
        )
        result_container.bgcolor = ft.Colors.with_opacity(0.1, color)
        result_container.visible = True
        
        # إعادة تعيين الزر
        progress_ring.visible = False
        submit_button.disabled = False
        submit_button.text = "إضافة الجدول"
        page.update()
    
    def reset_form():
        class_field.value = ""
        week_field.value = ""
        day_field.value = ""
        for field in materials_fields:
            field.value = ""
        page.update()

    # زر الإرسال
    submit_button = ft.ElevatedButton(
        content=ft.Row(
            [
                ft.Text("إضافة الجدول", size=get_font_size(), weight=ft.FontWeight.W_600),
                progress_ring,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        on_click=submit_data,
        width=get_field_width(),
        height=50,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=primary_color,
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=10),
            padding=15,
        ),
    )

    # دالة لتحديث جميع الأبعاد
    def update_layout(e=None):
        card_width = get_card_width()
        field_width = get_field_width()
        font_size = get_font_size()
        padding_size = get_padding()
        
        # تحديث البطاقة الرئيسية
        main_card.width = card_width
        
        # تحديث الحقول الأساسية
        for field in [class_field, week_field]:
            field.width = field_width
            field.height = 55
            field.text_size = font_size
            field.content_padding = padding_size
        
        # تحديث القائمة المنسدلة
        day_field.width = field_width
        day_field.text_size = font_size
        day_field.content_padding = padding_size
        
        # تحديث زر الإرسال
        submit_button.width = field_width
        submit_button.height = 50
        
        # تحديث زر إضافة مادة
        add_material_button.width = field_width
        
        # تحديث حقول المواد
        for field in materials_fields:
            field.width = field_width
            field.height = 55
            field.text_size = font_size
            field.content_padding = padding_size
        
        # تحديث نتيجة العرض
        result_container.padding = padding_size
        
        # تحديث نص زر إضافة مادة
        add_material_button.content.controls[1].size = font_size - 1
        
        page.update()

    # المحتوى الرئيسي
    form_content = ft.Column(
        [
            # الحقول الأساسية
            ft.Container(
                content=ft.Column(
                    [
                        class_field,
                        week_field,
                        day_field,
                    ],
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
            ),
            
            # قسم المواد الدراسية
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            "المواد الدراسية",
                            size=get_font_size() + 2,
                            weight=ft.FontWeight.W_600,
                            color=text_color,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Text(
                            "(5 مواد أساسية)",
                            size=get_font_size() - 1,
                            color=text_color,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        materials_container,
                        add_material_button,
                    ],
                    spacing=12,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
            ),
            
            # قسم الإرسال والنتائج
            ft.Container(
                content=ft.Column(
                    [
                        submit_button,
                        result_container,
                    ],
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=10,
            ),
        ],
        spacing=5,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
    
    # البطاقة الرئيسية
    main_card = ft.Container(
        content=ft.Column(
            [
                # الرأس الملون
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Icon(ft.Icons.CALENDAR_VIEW_WEEK, size=28, color="white"),
                                    ft.Text(
                                        "إضافة جدول دراسي",
                                        size=get_font_size() + 4,
                                        weight=ft.FontWeight.W_700,
                                        color="white",
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=12,
                            ),
                            ft.Text(
                                "املأ بيانات الجدول الدراسي للأسبوع",
                                size=get_font_size(),
                                color="white",
                                text_align=ft.TextAlign.CENTER,
                                opacity=0.9,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=20,
                    bgcolor=primary_color,
                    border_radius=ft.border_radius.only(top_left=15, top_right=15),
                ),
                
                # جسم النموذج
                ft.Container(
                    content=form_content,
                    padding=15,
                    bgcolor="white",
                ),
            ],
            spacing=0,
        ),
        width=get_card_width(),
        margin=10,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=12,
            color=ft.Colors.with_opacity(0.1, ft.Colors.BLACK),
            offset=ft.Offset(0, 3),
        ),
        border_radius=15,
        bgcolor="white",
    )
    
    # المحتوى الرئيسي للصفحة مع التمرير على الصفحة كاملة
    page_content = ft.Column(
        [
            ft.Container(height=10),
            main_card,
            ft.Container(height=10),
        ],
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,  # التمرير على مستوى الصفحة كاملة
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
    
    # إضافة المحتوى للصفحة
    page.add(page_content)
    
    # تحديث التخطيط عند تغيير حجم النافذة
    page.on_resize = update_layout
    
    # التهيئة الأولية
    update_layout()

def register(page: ft.Page, student):
    # إعدادات الصفحة
    page.title = "نظام إدارة المستخدمين"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f0f2f5"
    page.fonts = {
        "Cairo": "https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700&display=swap"
    }
    page.theme = ft.Theme(font_family="Cairo")

    # متغيرات التصميم
    primary_color = "#4f46e5"
    success_color = "#10b981"
    error_color = "#ef4444"
    text_color = "#374151"

    # عناصر الواجهة المحسنة
    user_id_field = ft.TextField(
        label="🆔 رقم المستخدم",
        width=350,
        height=60,
        keyboard_type=ft.KeyboardType.NUMBER,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.PERSON_OUTLINED,
    )
    
    name_field = ft.TextField(
        label="👤 اسم المستخدم",
        width=350,
        height=60,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.BADGE_OUTLINED,
    )
    
    password_field = ft.TextField(
        label="🔒 كلمة المرور",
        width=350,
        height=60,
        password=True,
        can_reveal_password=True,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.LOCK_OUTLINED,
    )
    
    items = [
        ft.PopupMenuItem('الصفحة الرئيسية', on_click=lambda e: navigate_to_show(page, student)),
        ft.PopupMenuItem('تسجيل خروج', on_click=lambda e: navigate_to_login(page)),
    ]
    if student == None:
        items.insert(1, ft.PopupMenuItem('أضافة مستخدم جديد', on_click=lambda e: navigate_to_add_new_user(page, student)))
        items.insert(2, ft.PopupMenuItem('أضافة جدول جديد', on_click=lambda e: navigate_to_add_table(page, student)))
        items.insert(3, ft.PopupMenuItem('تعديل الجداول', on_click=lambda e: navigate_to_edit_tables(page, student)))
    
    actions = [
        ft.PopupMenuButton(items=items, icon_color=ft.Colors.BLACK)
    ]
    
    page.appbar = ft.AppBar(
        title=ft.Text('Smart Class', color=ft.Colors.WHITE),
        shadow_color=ft.Colors.BLUE_ACCENT,
        center_title=True,
        bgcolor='#134f68',
        actions=actions
    )
    
    is_student_switch = ft.Switch(
        label="🎓 حساب طالب",
        value=False,
        active_color=primary_color,
    )
    
    class_field = ft.TextField(
        label="🏫 الصف الدراسي",
        width=350,
        height=60,
        keyboard_type=ft.KeyboardType.NUMBER,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.SCHOOL_OUTLINED,
        visible=False
    )
    
    result_container = ft.Container(
        content=ft.Text(
            "أدخل بيانات المستخدم الجديد",
            size=16,
            text_align=ft.TextAlign.CENTER,
            color=text_color,
        ),
        padding=20,
        border_radius=12,
        bgcolor="white",
        visible=True,
    )

    # مؤشر التحميل
    progress_ring = ft.ProgressRing(visible=False, width=20, height=20, stroke_width=2)

    # تحديث ظهور حقل الصف
    def on_student_changed(e):
        class_field.visible = is_student_switch.value
        page.update()
    
    is_student_switch.on_change = on_student_changed
    
    # دالة إرسال البيانات
    def submit_data(e):
        # تفعيل مؤشر التحميل
        progress_ring.visible = True
        submit_button.disabled = True
        submit_button.text = "جاري الإضافة..."
        page.update()
        
        try:
            # التحقق من الحقول المطلوبة
            if not all([user_id_field.value, name_field.value, password_field.value]):
                show_result("❌ يرجى ملء جميع الحقول المطلوبة", error_color)
                return
            
            # تحضير البيانات
            data = {
                'user_id': int(user_id_field.value),
                'name': name_field.value,
                'password': password_field.value,
                'student': bool(is_student_switch.value),
            }
            
            # إضافة الصف إذا كان طالب
            if is_student_switch.value:
                if not class_field.value:
                    show_result("❌ يرجى إدخال الصف الدراسي للطالب", error_color)
                    return
                data.update({'class': class_field.value})
            
            # إرسال الطلب

            result = new_user(data=data)['response']
            
            # عرض النتيجة
            show_result(f"✅ {result}", success_color)
            
            # تفريغ الحقول بعد الإرسال الناجح
            reset_form()
            
        except ValueError:
            show_result("❌ يرجى إدخال أرقام صحيحة في الحقول الرقمية", error_color)
        except Exception as ex:
            show_result(f"❌ حدث خطأ: {str(ex)}", error_color)
    
    def show_result(message, color):
        result_container.content = ft.Text(
            message,
            size=16,
            text_align=ft.TextAlign.CENTER,
            color=color,
            weight=ft.FontWeight.W_600
        )
        result_container.bgcolor = f"{color}15"
        result_container.visible = True
        
        # إعادة تعيين الزر
        progress_ring.visible = False
        submit_button.disabled = False
        submit_button.text = "إضافة مستخدم"
        page.update()
    
    def reset_form():
        user_id_field.value = ""
        name_field.value = ""
        password_field.value = ""
        class_field.value = ""
        is_student_switch.value = False
        class_field.visible = False
        page.update()
    
    # زر الإرسال المحسن
    submit_button = ft.ElevatedButton(
        content=ft.Row(
            [
                ft.Text("إضافة مستخدم", size=16, weight=ft.FontWeight.W_600),
                progress_ring,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        on_click=submit_data,
        width=350,
        height=55,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=primary_color,
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=20,
        ),
    )
    
    # المحتوى القابل للتمرير
    scrollable_content = ft.Column(
        [
            user_id_field,
            name_field,
            password_field,
            ft.Container(
                content=is_student_switch,
                padding=ft.padding.only(left=10),
            ),
            class_field,
            submit_button,
            result_container,
        ],
        spacing=20,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        scroll=ft.ScrollMode.ADAPTIVE,  # تمكين التمرير
        expand=True,  # التوسع لملء المساحة المتاحة
    )
    
    # إنشاء البطاقة الرئيسية مع تمرير
    main_card = ft.Container(
        content=ft.Column(
            [
                # الرأس الملون
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Icon(ft.Icons.PERSON_ADD, size=32, color="white"),
                                    ft.Text(
                                        "إضافة مستخدم جديد",
                                        size=24,
                                        weight=ft.FontWeight.W_700,
                                        color="white",
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=15,
                            ),
                            ft.Text(
                                "املأ النموذج أدناه لإضافة مستخدم جديد للنظام",
                                size=16,
                                color="white",
                                text_align=ft.TextAlign.CENTER,
                                opacity=0.9,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                    padding=30,
                    bgcolor=primary_color,
                    border_radius=ft.border_radius.only(top_left=20, top_right=20),
                ),
                
                # جسم النموذج مع تمرير
                ft.Container(
                    content=scrollable_content,
                    padding=30,
                    bgcolor="white",
                    expand=True,  # التوسع لملء المساحة
                ),
            ],
            spacing=0,
            expand=True,  # التوسع لملء المساحة
        ),
        width=450,
        height=600,  # ارتفاع ثابت للبطاقة
        margin=20,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=15,
            offset=ft.Offset(0, 4),
        ),
        border_radius=20,
        bgcolor="white",
    )
    
    # المحتوى الرئيسي مع تمرير كامل للصفحة
    page_content = ft.Column(
        [
            ft.Container(height=20),
            ft.Row(
                [main_card],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ],
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,  # تمكين التمرير للصفحة كاملة
    )
    
    # إضافة المحتوى للصفحة مع SafeArea
    page.add(
        ft.SafeArea(
            page_content
        )
    )


def show(page: ft.Page, student):
    # إعدادات الصفحة
    page.title = "نظام الجدول الدراسي"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f0f2f5"
    page.fonts = {
        "Cairo": "https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700&display=swap"
    }
    page.theme = ft.Theme(font_family="Cairo")
    page.scroll = ft.ScrollMode.ADAPTIVE  # تفعيل التمرير للصفحة كاملة

    items = [
        ft.PopupMenuItem('الصفحة الرئيسية', on_click=lambda e: navigate_to_show(page, student)),
        ft.PopupMenuItem('تسجيل خروج', on_click=lambda e: navigate_to_login(page)),
    ]
    if student == None:
        items.insert(1, ft.PopupMenuItem('أضافة مستخدم جديد', on_click=lambda e: navigate_to_add_new_user(page, student)))
        items.insert(2, ft.PopupMenuItem('أضافة جدول جديد', on_click=lambda e: navigate_to_add_table(page, student)))
        items.insert(3, ft.PopupMenuItem('تعديل الجداول', on_click=lambda e: navigate_to_edit_tables(page, student)))
    
    actions = [
        ft.PopupMenuButton(items=items, icon_color=ft.Colors.BLACK)
    ]
    
    page.appbar = ft.AppBar(
        title=ft.Text('Smart Class', color=ft.Colors.WHITE),
        shadow_color=ft.Colors.BLUE_ACCENT,
        center_title=True,
        bgcolor='#134f68',
        actions=actions
    )
    
    # متغيرات التصميم
    primary_color = "#4f46e5"
    success_color = "#10b981"
    error_color = "#ef4444"
    text_color = "#374151"

    # ألوان للأيام المختلفة
    day_colors = {
        1: "#e3f2fd",  # أزرق فاتح
        2: "#f3e5f5",  # بنفسجي فاتح
        3: "#e8f5e8",  # أخضر فاتح
        4: "#fff3e0",  # برتقالي فاتح
        5: "#fce4ec",  # وردي فاتح
        6: "#f1f8e9",  # أخضر فاتح جداً
        7: "#e0f2f1"   # فيروزي فاتح
    }

    # أسماء الأيام
    day_names = {
        1: "الأحد",
        2: "الاثنين", 
        3: "الثلاثاء",
        4: "الأربعاء",
        5: "الخميس",
        6: "الجمعة",
        7: "السبت"
    }

    if student == None:
        title = 'إدارة'
    else: title = student
    # عناصر الواجهة
    class_name_display = ft.Text(
        title,
        size=28,
        weight=ft.FontWeight.W_700,
        color="white",
        text_align=ft.TextAlign.CENTER
    )

    progress_ring = ft.ProgressRing(visible=False, width=25, height=25, stroke_width=3)

    # حاوية لعرض الجدول مع scrollbar واضح
    schedule_container = ft.Column(
        scroll=ft.ScrollMode.ADAPTIVE,
        expand=True,
        spacing=20,
    )

    # دالة لتحميل الجدول
    def load_schedule(e=None):
        # تفعيل مؤشر التحميل
        progress_ring.visible = True
        load_button.disabled = True
        load_button.text = "جاري التحميل..."
        schedule_container.controls.clear()
        page.update()

        try:
            # جلب البيانات من API
            response = show_table({'table': student})
            table_data = response['table']
            
            # تحديث اسم الصف
            if table_data:
                class_name = table_data[0][0]
                class_name_display.value = title
            
            # تنظيم البيانات حسب الأسبوع واليوم
            schedule_by_week = {}
            for item in table_data:
                class_name, week, day, subject, order = item
                
                if week not in schedule_by_week:
                    schedule_by_week[week] = {}
                
                if day not in schedule_by_week[week]:
                    schedule_by_week[week][day] = []
                
                schedule_by_week[week][day].append({
                    'subject': subject,
                    'order': order
                })
            
            # إنشاء واجهة الجدول
            for week_num, week_data in sorted(schedule_by_week.items()):
                # بطاقة الأسبوع
                week_card = ft.Container(
                    content=ft.Column([
                        # رأس بطاقة الأسبوع
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.CALENDAR_MONTH, color="white", size=24),
                                ft.Text(f"الأسبوع {week_num}", size=20, weight=ft.FontWeight.W_600, color="white"),
                            ]),
                            padding=20,
                            bgcolor=primary_color,
                            border_radius=ft.border_radius.only(top_left=15, top_right=15),
                        ),
                        # محتوى الأسبوع (الأيام)
                        ft.Column([
                            create_day_card(day_num, day_subjects) 
                            for day_num, day_subjects in sorted(week_data.items())
                        ], spacing=15)
                    ], spacing=0),
                    margin=ft.margin.only(bottom=10),
                    border_radius=15,
                    shadow=ft.BoxShadow(
                        spread_radius=1,
                        blur_radius=10,
                        offset=ft.Offset(0, 3),
                    ),
                    bgcolor="white",
                )
                
                schedule_container.controls.append(week_card)
            
            # إذا لم توجد بيانات
            if not table_data:
                schedule_container.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.SCHOOL_OUTLINED, size=64, color=text_color, opacity=0.5),
                            ft.Text("لا توجد بيانات للجدول الدراسي", size=18, color=text_color),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                        padding=40,
                        alignment=ft.alignment.center,
                        height=200,
                    )
                )
            
        except Exception as ex:
            schedule_container.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.ERROR_OUTLINE, size=64, color=error_color),
                        ft.Text(f"خطأ في تحميل البيانات: {str(ex)}", size=16, color=error_color),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                    padding=40,
                    alignment=ft.alignment.center,
                    height=200,
                )
            )
        
        # إعادة تعيين الزر
        progress_ring.visible = False
        load_button.disabled = False
        load_button.text = "تحديث الجدول"
        page.update()

    def create_day_card(day_num, subjects):
        """إنشاء بطاقة اليوم مع المواد"""
        day_name = day_names.get(day_num, f"اليوم {day_num}")
        day_color = day_colors.get(day_num, "#f5f5f5")
        
        # ترتيب المواد حسب الترتيب
        sorted_subjects = sorted(subjects, key=lambda x: x['order'])
        
        return ft.Container(
            content=ft.Column([
                # رأس اليوم
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CALENDAR_TODAY, color=primary_color, size=20),
                        ft.Text(day_name, size=18, weight=ft.FontWeight.W_600, color=primary_color),
                    ]),
                    padding=15,
                    bgcolor=day_color,
                    border_radius=10,
                ),
                # قائمة المواد
                ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Container(
                                content=ft.Text(str(subject['order']), 
                                              size=14, 
                                              weight=ft.FontWeight.W_600, 
                                              color="white"),
                                width=30,
                                height=30,
                                alignment=ft.alignment.center,
                                bgcolor=primary_color,
                                border_radius=15,
                            ),
                            ft.Text(subject['subject'], 
                                  size=16, 
                                  weight=ft.FontWeight.W_500,
                                  expand=True),
                            ft.Icon(ft.Icons.BOOK_OUTLINED, color=primary_color, size=20),
                        ], alignment=ft.MainAxisAlignment.START),
                        padding=ft.padding.symmetric(horizontal=15, vertical=12),
                        border=ft.border.all(1, "#e5e7eb"),
                        border_radius=8,
                        margin=ft.margin.symmetric(horizontal=10, vertical=3),
                    )
                    for subject in sorted_subjects
                ], spacing=5),
            ], spacing=0),
            margin=ft.margin.symmetric(horizontal=15, vertical=10),
            border_radius=12,
            bgcolor="white",
        )

    # زر تحميل الجدول
    load_button = ft.ElevatedButton(
        content=ft.Row(
            [
                ft.Text("تحديث الجدول", size=16, weight=ft.FontWeight.W_600),
                progress_ring,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        on_click=load_schedule,
        width=200,
        height=50,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=primary_color,
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=20,
        ),
    )

    # المحتوى الرئيسي مع تمرير مضمون
    main_content = ft.Container(
        content=ft.Column(
            [
                # الرأس الثابت
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Icon(ft.Icons.SCHOOL, size=36, color="white"),
                                    class_name_display,
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=15,
                            ),
                            ft.Text(
                                "الجدول الدراسي",
                                size=18,
                                color="white",
                                text_align=ft.TextAlign.CENTER,
                                opacity=0.9,
                            ),
                            ft.Container(
                                content=load_button,
                                margin=ft.margin.only(top=15),
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                    padding=30,
                    bgcolor=primary_color,
                ),
                
                # جسم الجدول القابل للتمرير
                ft.Container(
                    content=schedule_container,
                    padding=20,
                    expand=True,
                ),
            ],
            spacing=0,
            expand=True,
        ),
        expand=True,
    )

    # إضافة محتوى قابل للتمرير للصفحة
    scrollable_page = ft.Column(
        [
            ft.Container(height=10),
            main_content,
        ],
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
    )

    # إضافة المحتوى للصفحة
    page.add(
        ft.SafeArea(
            scrollable_page
        )
    )

    # تحميل الجدول تلقائياً عند البدء
    load_schedule()

def main(page: ft.Page):
    # إعدادات الصفحة
    page.title = "نظام تسجيل الدخول"
    page.padding = 20
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f0f2f5"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # متغيرات التصميم
    primary_color = "#4f46e5"
    success_color = "#10b981"
    error_color = "#ef4444"
    text_color = "#374151"

    # دالة لحساب الأبعاد المتجاوبة
    def get_card_width():
        page_width = page.width
        if page_width < 500:
            return page_width - 40
        elif page_width < 768:
            return 400
        else:
            return 450

    def get_field_width():
        card_width = get_card_width()
        return min(320, card_width - 60)

    # عناصر واجهة تسجيل الدخول
    username_field = ft.TextField(
        label="👤 اسم المستخدم",
        width=get_field_width(),
        height=60,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.PERSON_OUTLINED,
    )
    
    password_field = ft.TextField(
        label="🔒 كلمة المرور",
        width=get_field_width(),
        height=60,
        password=True,
        can_reveal_password=True,
        border_color=primary_color,
        focused_border_color=primary_color,
        text_size=16,
        content_padding=15,
        border_radius=12,
        filled=True,
        fill_color="white",
        prefix_icon=ft.Icons.LOCK_OUTLINED,
    )
    
    result_container = ft.Container(
        content=ft.Text(
            "أدخل بيانات تسجيل الدخول",
            size=16,
            text_align=ft.TextAlign.CENTER,
            color=text_color,
        ),
        padding=20,
        border_radius=12,
        bgcolor="white",
        visible=True,
    )

    # مؤشر التحميل
    progress_ring = ft.ProgressRing(visible=False, width=20, height=20, stroke_width=2)

    # دالة تسجيل الدخول (وهمية للعرض)
    def login_user(e):
        # تفعيل مؤشر التحميل
        progress_ring.visible = True
        page.update()
        
        # التحقق من الحقول
        if not username_field.value or not password_field.value:
            show_result("❌ يرجى ملء جميع الحقول المطلوبة", error_color)
            return
        data = {
            'id':username_field.value,
            'password':password_field.value
        }
        data = login_(data)
        if data['login']:
            navigate_to_show(page, data['class'])
        else:
            show_result("❌ اسم المستخدم أو كلمة المرور غير صحيحة", error_color)
    
    def show_result(message, color):
        result_container.content = ft.Text(
            message,
            size=16,
            text_align=ft.TextAlign.CENTER,
            color=color,
            weight=ft.FontWeight.W_600
        )
        result_container.bgcolor = f"{color}15"
        result_container.visible = True
        
        # إعادة تعيين الزر
        progress_ring.visible = False
        page.update()
    
    def reset_form():
        username_field.value = ""
        password_field.value = ""
        page.update()

    # زر تسجيل الدخول
    login_button = ft.ElevatedButton(
        content=ft.Row(
            [
                ft.Text("تسجيل الدخول", size=16, weight=ft.FontWeight.W_600),
                progress_ring,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        on_click=login_user,
        width=get_field_width(),
        height=55,
        style=ft.ButtonStyle(
            color="white",
            bgcolor=primary_color,
            elevation=2,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=20,
        ),
    )

    # دالة لتحديث الأبعاد
    def update_layout(e=None):
        card_width = get_card_width()
        field_width = get_field_width()
        
        main_card.width = card_width
        username_field.width = field_width
        password_field.width = field_width
        
        page.update()

    # المحتوى الرئيسي
    login_content = ft.Column(
        [
            username_field,
            password_field,
            login_button,
            result_container,
        ],
        spacing=20,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
    
    # البطاقة الرئيسية
    main_card = ft.Container(
        content=ft.Column(
            [
                # الرأس الملون
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Icon(ft.Icons.LOGIN, size=32, color="white"),
                                    ft.Text(
                                        "تسجيل الدخول",
                                        size=24,
                                        weight=ft.FontWeight.W_700,
                                        color="white",
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=15,
                            ),
                            ft.Text(
                                "أدخل بياناتك للوصول إلى حسابك",
                                size=16,
                                color="white",
                                text_align=ft.TextAlign.CENTER,
                                opacity=0.9,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                    padding=30,
                    bgcolor=primary_color,
                    border_radius=ft.border_radius.only(top_left=20, top_right=20),
                ),
                
                # جسم النموذج
                ft.Container(
                    content=login_content,
                    padding=30,
                    bgcolor="white",
                ),
            ],
            spacing=0,
        ),
        width=get_card_width(),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=15,
            offset=ft.Offset(0, 4),
        ),
        border_radius=20,
        bgcolor="white",
    )
    
    # إضافة المحتوى للصفحة
    page.add(main_card)
    
    # تحديث التخطيط عند تغيير حجم النافذة
    page.on_resize = update_layout


if __name__ == '__main__':
    ft.app(target=main)