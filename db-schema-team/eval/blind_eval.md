# Сліпе оцінювання звітів (0 — погано, 1 — задовільно, 2 — добре)

---
## SAMPLE_01 (Запит R4)
> Медична клініка: пацієнти записуються на прийом до лікарів різних спеціальностей, лікарі ведуть електронні картки прийомів і виписують рецепти.

# Медична клініка
Схема бази даних для управління пацієнтами, записами на прийом до лікарів, електронними медичними картками та рецептами.

## Таблиці
### `patients`
Зберігає інформацію про пацієнтів клініки.
- `patient_id`: `BIGINT` (PK, NOT NULL)
- `first_name`: `VARCHAR(100)` (NOT NULL)
- `last_name`: `VARCHAR(100)` (NOT NULL)
- `date_of_birth`: `DATE` (NOT NULL)
- `phone`: `VARCHAR(30)` (UNIQUE, NOT NULL)

### `specialties`
Довідник медичних спеціальностей лікарів.
- `specialty_id`: `BIGINT` (PK, NOT NULL)
- `name`: `VARCHAR(100)` (UNIQUE, NOT NULL)

### `doctors`
Зберігає інформацію про лікарів та їхню спеціальність.
- `doctor_id`: `BIGINT` (PK, NOT NULL)
- `specialty_id`: `BIGINT` (NOT NULL)
- `first_name`: `VARCHAR(100)` (NOT NULL)
- `last_name`: `VARCHAR(100)` (NOT NULL)
- `email`: `VARCHAR(150)` (UNIQUE, NOT NULL)
- **FK**: `specialty_id` -> `specialties.specialty_id` (ON DELETE RESTRICT)

### `appointments`
Записи пацієнтів на прийом до лікарів.
- `appointment_id`: `BIGINT` (PK, NOT NULL)
- `patient_id`: `BIGINT` (NOT NULL)
- `doctor_id`: `BIGINT` (NOT NULL)
- `appointment_time`: `TIMESTAMP` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- **FK**: `patient_id` -> `patients.patient_id` (ON DELETE CASCADE)
- **FK**: `doctor_id` -> `doctors.doctor_id` (ON DELETE RESTRICT)

### `medical_records`
Електронні картки прийомів, що містять діагноз та призначення.
- `record_id`: `BIGINT` (PK, NOT NULL)
- `appointment_id`: `BIGINT` (UNIQUE, NOT NULL)
- `diagnosis`: `TEXT` (NOT NULL)
- `notes`: `TEXT`
- **FK**: `appointment_id` -> `appointments.appointment_id` (ON DELETE CASCADE)

### `prescriptions`
Рецепти на ліки, виписані під час медичного огляду.
- `prescription_id`: `BIGINT` (PK, NOT NULL)
- `record_id`: `BIGINT` (NOT NULL)
- `medication_name`: `VARCHAR(150)` (NOT NULL)
- `dosage`: `VARCHAR(100)` (NOT NULL)
- `valid_until`: `DATE` (NOT NULL)
- **FK**: `record_id` -> `medical_records.record_id` (ON DELETE CASCADE)

## Припущення
- Один пацієнт може мати багато записів на прийом.
- Один лікар має одну основну спеціальність, але спеціальність може належати багатьом лікарям.
- Один запис на прийом відповідає рівно одній електронній медичній картці.
- В одному медичному записі може бути виписано кілька рецептів на різні медикаменти.

## Перевірка нормалізації (оцінка 5/5)
Схема повністю відповідає вимогам нормалізації до рівня 3NF/BCNF. Усі таблиці мають первинні ключі, відсутні транзитивні залежності чи складені ключі з частковими залежностями.

## Рекомендації щодо індексів
- **appointments(doctor_id, appointment_time)** [BTREE]: Оптимізація пошуку розкладу конкретного лікаря за часом прийому.
- **appointments(patient_id)** [BTREE]: Швидкий пошук усіх записів та історії відвідувань для конкретного пацієнта.
- **doctors(specialty_id)** [BTREE]: Швидка фільтрація лікарів за певною медичною спеціальністю під час запису.
- **prescriptions(record_id)** [BTREE]: Швидке отримання всіх рецептів, виписаних у рамках конкретного медичного прийому.
- *Примітка*: Часові інтервали прийомів в таблиці appointments можуть потребувати додаткової перевірки на перетин для уникнення подвійного запису на один час.
- *Примітка*: Таблиця appointments з часом може стати великою, тому в майбутньому варто розглянути її партиціювання за датою (appointment_time).

---
## SAMPLE_02 (Запит R2)
> Інтернет-магазин електроніки: каталог товарів із категоріями, кошик покупця, оформлення замовлень із позиціями та облік оплат і доставки.

# База даних інтернет-магазину електроніки
Схема охоплює управління каталогом товарів, категоріями, кошиком користувача, оформленням замовлень з позиціями, а також облік оплат та доставки.

## Таблиці
### `users`
Облікові записи покупців та адміністраторів магазину.
- `user_id`: `BIGINT` (PK, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `password_hash`: `VARCHAR(255)` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)

### `categories`
Ієрархічні категорії товарів електроніки.
- `category_id`: `BIGINT` (PK, NOT NULL)
- `parent_category_id`: `BIGINT`
- `name`: `VARCHAR(100)` (NOT NULL)
- **FK**: `parent_category_id` -> `categories.category_id` (ON DELETE SET NULL)

### `products`
Каталог товарів електроніки з ціною та залишком на складі.
- `product_id`: `BIGINT` (PK, NOT NULL)
- `category_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `price`: `NUMERIC(10, 2)` (NOT NULL)
- `stock_quantity`: `INTEGER` (NOT NULL)
- **FK**: `category_id` -> `categories.category_id` (ON DELETE RESTRICT)

### `cart_items`
Товари, які користувачі додали до своїх кошиків.
- `cart_item_id`: `BIGINT` (PK, NOT NULL)
- `user_id`: `BIGINT` (NOT NULL)
- `product_id`: `BIGINT` (NOT NULL)
- `quantity`: `INTEGER` (NOT NULL)
- **FK**: `user_id` -> `users.user_id` (ON DELETE CASCADE)
- **FK**: `product_id` -> `products.product_id` (ON DELETE CASCADE)

### `orders`
Оформлені замовлення покупців із загальною сумою та статусом.
- `order_id`: `BIGINT` (PK, NOT NULL)
- `user_id`: `BIGINT` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- `total_amount`: `NUMERIC(10, 2)` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `user_id` -> `users.user_id` (ON DELETE RESTRICT)

### `order_items`
Позиції конкретного замовлення із фіксацією ціни на момент покупки.
- `order_item_id`: `BIGINT` (PK, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `product_id`: `BIGINT` (NOT NULL)
- `quantity`: `INTEGER` (NOT NULL)
- `unit_price`: `NUMERIC(10, 2)` (NOT NULL)
- **FK**: `order_id` -> `orders.order_id` (ON DELETE CASCADE)
- **FK**: `product_id` -> `products.product_id` (ON DELETE RESTRICT)

### `payments`
Облік оплат за замовленнями.
- `payment_id`: `BIGINT` (PK, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `amount`: `NUMERIC(10, 2)` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- `paid_at`: `TIMESTAMP`
- **FK**: `order_id` -> `orders.order_id` (ON DELETE RESTRICT)

### `shipments`
Облік доставки замовлень покупцю.
- `shipment_id`: `BIGINT` (PK, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `carrier`: `VARCHAR(100)` (NOT NULL)
- `tracking_number`: `VARCHAR(100)` (UNIQUE, NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- **FK**: `order_id` -> `orders.order_id` (ON DELETE RESTRICT)

## Припущення
- Один користувач має один постійний кошик, який очищається після оформлення замовлення.
- Ціна товару у замовленні фіксується окремо від каталогу через можливі зміни цін у майбутньому.
- Категорії можуть мати підкатегорії завдяки самопосилаючому зовнішньому ключу.
- Допускається кілька транзакцій оплати на одне замовлення або часткові платежі.

## Перевірка нормалізації (оцінка 5/5)
Схема повністю відповідає вимогам третьої нормальної форми (3NF): немає транзитивних залежностей, складених ключів що призводять до часткових залежностей чи багатозначних атрибутів.

## Рекомендації щодо індексів
- **products(category_id)** [BTREE]: Пришвидшує вибірку та фільтрацію товарів за конкретною категорією в каталозі.
- **cart_items(user_id)** [BTREE]: Забезпечує швидкий пошук вмісту кошика для поточного користувача.
- **orders(user_id)** [BTREE]: Дозволяє ефективно формувати історію замовлень для кожного покупця.
- **order_items(order_id)** [BTREE]: Оптимізує отримання всіх позицій та розрахунок загальної суми для замовлення.
- *Примітка*: Для таблиці order_items варто слідкувати за зростанням обсягу даних та за необхідності налаштувати партиціонування за датою замовлення у майбутньому.
- *Примітка*: Пошук у каталозі за назвою товару може потребувати повнотекстового індексу GIN на колоноку title таблиці products у разі великого асортименту.

---
## SAMPLE_03 (Запит R2)
> Інтернет-магазин електроніки: каталог товарів із категоріями, кошик покупця, оформлення замовлень із позиціями та облік оплат і доставки.

# Схема бази даних інтернет-магазину електроніки
Модель охоплює каталог товарів з категоріями, управління кошиком користувача, оформлення замовлень разом із товарними позиціями, а також облік оплат та інформацію про доставку.

## Таблиці
### `categories`
Таблиця для зберігання категорій товарів з можливістю ієрархічної структури.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `name`: `VARCHAR(255)` (NOT NULL)
- `parent_id`: `BIGINT`
- **FK**: `parent_id` -> `categories.id` (ON DELETE SET NULL)

### `products`
Таблиця товарів інтернет-магазину електроніки.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `category_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `price`: `NUMERIC(10,2)` (NOT NULL)
- `stock_quantity`: `INTEGER` (NOT NULL)
- **FK**: `category_id` -> `categories.id` (ON DELETE RESTRICT)

### `carts`
Таблиця кошика покупця для збереження вибраних товарів перед оформленням замовлення.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `user_id`: `BIGINT` (NOT NULL)
- `product_id`: `BIGINT` (NOT NULL)
- `quantity`: `INTEGER` (NOT NULL)
- **FK**: `product_id` -> `products.id` (ON DELETE CASCADE)

### `orders`
Таблиця оформлених замовлень покупців.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `user_id`: `BIGINT` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)

### `order_items`
Таблиця товарних позицій, що входять до конкретного замовлення.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `product_id`: `BIGINT` (NOT NULL)
- `quantity`: `INTEGER` (NOT NULL)
- `unit_price`: `NUMERIC(10,2)` (NOT NULL)
- **FK**: `order_id` -> `orders.id` (ON DELETE CASCADE)
- **FK**: `product_id` -> `products.id` (ON DELETE RESTRICT)

### `payments`
Таблиця для обліку оплат за замовленнями.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `amount`: `NUMERIC(10,2)` (NOT NULL)
- `payment_status`: `VARCHAR(50)` (NOT NULL)
- `paid_at`: `TIMESTAMP`
- **FK**: `order_id` -> `orders.id` (ON DELETE RESTRICT)

### `shipments`
Таблиця обліку доставки замовлень.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `order_id`: `BIGINT` (NOT NULL)
- `tracking_number`: `VARCHAR(100)` (UNIQUE)
- `shipping_status`: `VARCHAR(50)` (NOT NULL)
- `delivery_address`: `TEXT` (NOT NULL)
- **FK**: `order_id` -> `orders.id` (ON DELETE RESTRICT)

## Припущення
- Таблиця користувачів (users) винесена за межі даної схеми, тому зв'язки з користувачами реалізовані лише через поле user_id без зовнішнього ключа.
- Ціна товару в замовленні (unit_price) фіксується окремо в order_items на момент оформлення замовлення, щоб уникнути впливу майбутніх змін цін у каталозі.
- Оплата і доставка можуть мати зв'язок один-до-багатьох або один-до-одного залежно від процесу; тут прийнято відношення по одному запису на замовлення умовно.
- Кошик зберігається в базі даних для зареєстрованих користувачів, а не тільки в сесії.

## Перевірка нормалізації (оцінка 5/5)
Схема спроєктована якісно, повністю відповідає вимогам третьої нормальної форми (3NF) та правила Бойса-Кодда (BCNF). Відсутні зайві дублювання, транзитивні або часткові залежності, атомарність даних дотримана.

## Рекомендації щодо індексів
- **products(category_id)** [BTREE]: Індекс прискорює вибірку та фільтрацію товарів за певною категорією каталогу.
- **carts(user_id)** [BTREE]: Індекс оптимізує швидкий пошук товарів у кошику конкретного користувача.
- **orders(user_id, created_at)** [BTREE]: Композитний індекс прискорює пошук історії замовлень користувача із сортуванням за датою створення.
- **order_items(order_id)** [BTREE]: Індекс забезпечує ефективне з'єднання замовлень із їхніми товарними позиціями.
- **payments(order_id)** [BTREE]: Індекс прискорює перевірку статусу та пошук інформації про оплату за ідентифікатором замовлення.
- **shipments(order_id)** [BTREE]: Індекс оптимізує зв'язок замовлення з його параметрами та статусом доставки.
- *Примітка*: Часті операції оновлення кошика (carts) можуть спричиняти накладні витрати на підтримку індексів для активних користувачів.
- *Примітка*: Фільтрація товарів за ціною та характеристиками в таблиці products вимагатиме додаткових індексів, якщо обсяг каталогу суттєво зросте.
- *Примітка*: Таблиця orders може стати вузьким місцем при аналітичних запитах; для великих обсягів даних варто розглянути партиціонування за датою created_at.

---
## SAMPLE_04 (Запит R5)
> Сервіс бронювання переговорних кімнат в офісі: співробітники бронюють кімнати з певним обладнанням на часові слоти, можуть запрошувати учасників і скасовувати бронювання.

# Схема бази даних сервісу бронювання переговорних кімнат
Доменне рішення для керування офісними переговорними кімнатами, обладнанням, бронюваннями та учасниками зустрічей.

## Таблиці
### `rooms`
Зберігає інформацію про переговорні кімнати в офісі
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `name`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `capacity`: `INTEGER` (NOT NULL)
- `location`: `VARCHAR(255)` (NOT NULL)

### `equipment`
Довідник можливого обладнання для переговорних кімнат
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `name`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `description`: `TEXT`

### `room_equipment`
Зв'язує переговорні кімнати з доступним у них обладнанням
- `room_id`: `BIGINT` (PK, NOT NULL)
- `equipment_id`: `BIGINT` (PK, NOT NULL)
- `quantity`: `INTEGER` (NOT NULL)
- **FK**: `room_id` -> `rooms.id` (ON DELETE CASCADE)
- **FK**: `equipment_id` -> `equipment.id` (ON DELETE CASCADE)

### `users`
Співробітники компанії, які можуть бронювати кімнати та бути учасниками
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(255)` (NOT NULL)

### `bookings`
Записи про бронювання кімнат на часові слоти співробітниками
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `room_id`: `BIGINT` (NOT NULL)
- `user_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `start_time`: `TIMESTAMP` (NOT NULL)
- `end_time`: `TIMESTAMP` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- **FK**: `room_id` -> `rooms.id` (ON DELETE RESTRICT)
- **FK**: `user_id` -> `users.id` (ON DELETE RESTRICT)

### `booking_participants`
Список запрошених учасників до кожного бронювання
- `booking_id`: `BIGINT` (PK, NOT NULL)
- `user_id`: `BIGINT` (PK, NOT NULL)
- `attendance_status`: `VARCHAR(50)` (NOT NULL)
- **FK**: `booking_id` -> `bookings.id` (ON DELETE CASCADE)
- **FK**: `user_id` -> `users.id` (ON DELETE CASCADE)

## Припущення
- Скасування бронювання реалізується через зміну статусу в таблиці bookings (наприклад, 'cancelled'), а не видаленням запису.
- Учасники бронювання додаються з таблиці користувачів, статуси участі та бронювання зберігаються як рядки для спрощення.
- Обладнання закріплене за кімнатами на постійній основі в таблиці room_equipment, окреме бронювання обладнання не вимагається бізнес-логікою.

## Перевірка нормалізації (оцінка 5/5)
Схема спроєктована дуже якісно, перебуває у третій нормальній формі (3NF) та потенціално у формі Бойса-Кодда (BCNF). Усі таблиці мають первинні ключі, відсутні складені ключі з транзитивними залежностями чи повторювані групи, а зв'язки багато-до-багатьох реалізовані через коректні проміжні таблиці.

## Рекомендації щодо індексів
- **bookings(room_id, start_time, end_time)** [BTREE]: Індекс оптимізує перевірку наявності перетинів часу бронювання для конкретної кімнати перед створенням нового запису.
- **bookings(user_id)** [BTREE]: Індекс прискорює пошук усіх бронювань, створених конкретним користувачем.
- **booking_participants(user_id)** [BTREE]: Індекс дозволяє швидко знаходити зустрічі, на які запрошено певного користувача (календар користувача).
- **room_equipment(equipment_id)** [BTREE]: Індекс прискорює пошук кімнат, які оснащені певним типом обладнання.
- *Примітка*: Перевірка перетинів часових інтервалів під час бронювання кімнат може викликати навантаження, якщо залучаються великі обсяги історичних даних; рекомендовано фільтрувати активні бронювання за статусом.
- *Примітка*: Пошук вільних кімнат за місткістю та наявністю обладнання вимагатиме складних з'єднань між таблицями rooms, room_equipment та bookings.
- *Примітка*: З часом таблиця bookings може суттєво зростати, що вимагатиме її партиціонування за діапазонами дат (start_time).

---
## SAMPLE_05 (Запит R3)
> Платформа онлайн-курсів: викладачі створюють курси з модулями й уроками, студенти записуються на курси, здають завдання та отримують оцінки.

# Онлайн-платформа курсів
Схема бази даних для керування онлайн-курсами, модулями, уроками, студентами, реєстраціями та оцінками завдань.

## Таблиці
### `users`
Зберігає інформацію про користувачів платформи (студентів та викладачів)
- `user_id`: `BIGINT` (PK, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(255)` (NOT NULL)
- `role`: `VARCHAR(50)` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)

### `courses`
Курси, створені викладачами
- `course_id`: `BIGINT` (PK, NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `description`: `TEXT`
- `instructor_id`: `BIGINT` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `instructor_id` -> `users.user_id` (ON DELETE CASCADE)

### `modules`
Модулі всередині курсів
- `module_id`: `BIGINT` (PK, NOT NULL)
- `course_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `sequence_order`: `INTEGER` (NOT NULL)
- **FK**: `course_id` -> `courses.course_id` (ON DELETE CASCADE)

### `lessons`
Уроки всередині модулів
- `lesson_id`: `BIGINT` (PK, NOT NULL)
- `module_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `content`: `TEXT`
- `sequence_order`: `INTEGER` (NOT NULL)
- **FK**: `module_id` -> `modules.module_id` (ON DELETE CASCADE)

### `enrollments`
Записи студентів на курси
- `enrollment_id`: `BIGINT` (PK, NOT NULL)
- `student_id`: `BIGINT` (NOT NULL)
- `course_id`: `BIGINT` (NOT NULL)
- `enrolled_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `student_id` -> `users.user_id` (ON DELETE CASCADE)
- **FK**: `course_id` -> `courses.course_id` (ON DELETE CASCADE)

### `assignments`
Завдання до уроків
- `assignment_id`: `BIGINT` (PK, NOT NULL)
- `lesson_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `description`: `TEXT`
- **FK**: `lesson_id` -> `lessons.lesson_id` (ON DELETE CASCADE)

### `submissions`
Здані студентами завдання та їх оцінки
- `submission_id`: `BIGINT` (PK, NOT NULL)
- `assignment_id`: `BIGINT` (NOT NULL)
- `student_id`: `BIGINT` (NOT NULL)
- `submitted_at`: `TIMESTAMP` (NOT NULL)
- `grade`: `INTEGER`
- `feedback`: `TEXT`
- **FK**: `assignment_id` -> `assignments.assignment_id` (ON DELETE CASCADE)
- **FK**: `student_id` -> `users.user_id` (ON DELETE CASCADE)

## Припущення
- Користувачі можуть бути як студентами, так і викладачами, тому ролі зберігаються в одному полі таблиці users.
- Один курс містить кілька модулів, а кожен модуль містить кілька уроків.
- Студент може записуватися на багато курсів, а на один курс можуть записуватися багато студентів через таблицю enrollment.

## Перевірка нормалізації (оцінка 5/5)
Схема повністю відповідає вимогам третьої нормальної форми (3NF). Усі таблиці мають первинні ключі, відсутні транзитивні залежності та дублювання даних.

## Рекомендації щодо індексів
- **courses(instructor_id)** [BTREE]: Пришвидшує пошук усіх курсів, створених конкретним викладачем.
- **modules(course_id, sequence_order)** [BTREE]: Допомагає швидко витягувати модулі курсу у правильній послідовності.
- **lessons(module_id, sequence_order)** [BTREE]: Оптимізує отримання списку уроків всередині модуля за порядком.
- **enrollments(student_id, course_id)** [UNIQUE]: Запобігає дублюванню записів одного студента на той самий курс та пришвидшує перевірку участі.
- **submissions(student_id, assignment_id)** [BTREE]: Дозволяє викладачам та студентам швидко знаходити здані роботи за конкретним завданням чи студентом.
- *Примітка*: Для таблиці submissions може знадобитися партиціонування за часом (submitted_at) при значному зростанні кількості зданих робіт.
- *Примітка*: Пошук за текстом контенту уроків та завдань можна оптимізувати через повнотекстовий індекс (GIN) у майбутньому.

---
## SAMPLE_06 (Запит R4)
> Медична клініка: пацієнти записуються на прийом до лікарів різних спеціальностей, лікарі ведуть електронні картки прийомів і виписують рецепти.

# Схема бази даних медичної клініки
Модель охоплює облік пацієнтів, лікарів, їхніх спеціальностей, записів на прийом та виписаних рецептів.

## Таблиці
### `specialties`
Довідник медичних спеціальностей лікарів
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `name`: `VARCHAR(100)` (UNIQUE, NOT NULL)

### `doctors`
Інформація про лікарів клініки
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `first_name`: `VARCHAR(50)` (NOT NULL)
- `last_name`: `VARCHAR(50)` (NOT NULL)
- `specialty_id`: `BIGINT` (NOT NULL)
- **FK**: `specialty_id` -> `specialties.id` (ON DELETE RESTRICT)

### `patients`
Інформація про пацієнтів клініки
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `first_name`: `VARCHAR(50)` (NOT NULL)
- `last_name`: `VARCHAR(50)` (NOT NULL)
- `birth_date`: `DATE` (NOT NULL)
- `phone`: `VARCHAR(20)` (UNIQUE, NOT NULL)

### `appointments`
Записи пацієнтів на прийом до лікарів та електронні картки прийомів
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `patient_id`: `BIGINT` (NOT NULL)
- `doctor_id`: `BIGINT` (NOT NULL)
- `appointment_time`: `TIMESTAMP` (NOT NULL)
- `diagnosis`: `TEXT`
- **FK**: `patient_id` -> `patients.id` (ON DELETE CASCADE)
- **FK**: `doctor_id` -> `doctors.id` (ON DELETE RESTRICT)

### `prescriptions`
Рецепти, виписані за результатами прийому
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `appointment_id`: `BIGINT` (NOT NULL)
- `medication_name`: `VARCHAR(255)` (NOT NULL)
- `dosage`: `VARCHAR(255)` (NOT NULL)
- **FK**: `appointment_id` -> `appointments.id` (ON DELETE CASCADE)

## Припущення
- Лікар може мати лише одну основну спеціальність у цій моделі.
- Електронна картка прийому об'єднана з сутністю запису на прийом для спрощення зв'язку з діагнозом.
- На один прийом може бути виписано кілька медикаментів у таблиці рецептів.

## Перевірка нормалізації (оцінка 5/5)
Схема спроєктована якісно та повністю відповідає вимогам третьої нормальної форми (3NF) та BCNF. Відсутні неатомарні значення, часткові чи транзитивні залежності. Зв'язки між сутностями реалізовано коректно через первинні та зовнішні ключі.

## Рекомендації щодо індексів
- **doctors(specialty_id)** [BTREE]: Прискорює фільтрацію та пошук лікарів за певною медичною спеціальністю.
- **appointments(doctor_id, appointment_time)** [BTREE]: Оптимізує перегляд розкладу лікаря та запобігає перетину часу записів на прийом.
- **appointments(patient_id, appointment_time)** [BTREE]: Дозволяє швидко сформувати історію візитів та хронологію прийомів для конкретного пацієнта.
- **prescriptions(appointment_id)** [BTREE]: Забезпечує швидкий пошук виписаних медикаментів за конкретним прийомом або електронною карткою.
- *Примітка*: Таблиця appointments може створювати вузькі місця при пошуку вільних слотів для запису, якщо не індексувати комбінацію doctor_id та appointment_time.
- *Примітка*: Пошук пацієнтів за прізвищем та ім'ям може вимагати додаткового індексу, оскільки у схемі унікальним є лише номер телефону.
- *Примітка*: Аналітика діагнозів у таблиці appointments вимагатиме повнотекстового пошуку або окремих індексів при зростанні обсягу даних.

---
## SAMPLE_07 (Запит R5)
> Сервіс бронювання переговорних кімнат в офісі: співробітники бронюють кімнати з певним обладнанням на часові слоти, можуть запрошувати учасників і скасовувати бронювання.

# Office Meeting Room Booking System
Система для бронювання переговорних кімнат, керування обладнанням, запрошення учасників та обробки слотів часу.

## Таблиці
### `rooms`
Зберігає інформацію про переговорні кімнати
- `room_id`: `BIGINT` (PK, NOT NULL)
- `room_name`: `VARCHAR(100)` (UNIQUE, NOT NULL)
- `capacity`: `INTEGER` (NOT NULL)

### `equipment`
Довідник можливого обладнання в кімнатах
- `equipment_id`: `BIGINT` (PK, NOT NULL)
- `equipment_name`: `VARCHAR(100)` (UNIQUE, NOT NULL)

### `room_equipment`
Зв'язок між кімнатами та обладнанням, що в них встановлене
- `room_id`: `BIGINT` (PK, NOT NULL)
- `equipment_id`: `BIGINT` (PK, NOT NULL)
- **FK**: `room_id` -> `rooms.room_id` (ON DELETE CASCADE)
- **FK**: `equipment_id` -> `equipment.equipment_id` (ON DELETE CASCADE)

### `users`
Співробітники компанії, які можуть бронювати кімнати
- `user_id`: `BIGINT` (PK, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(150)` (NOT NULL)

### `bookings`
Основна інформація про бронювання кімнат на часові слоти
- `booking_id`: `BIGINT` (PK, NOT NULL)
- `room_id`: `BIGINT` (NOT NULL)
- `organizer_id`: `BIGINT` (NOT NULL)
- `start_time`: `TIMESTAMP` (NOT NULL)
- `end_time`: `TIMESTAMP` (NOT NULL)
- `status`: `VARCHAR(50)` (NOT NULL)
- **FK**: `room_id` -> `rooms.room_id` (ON DELETE RESTRICT)
- **FK**: `organizer_id` -> `users.user_id` (ON DELETE RESTRICT)

### `booking_participants`
Список запрошених учасників на зустріч
- `booking_id`: `BIGINT` (PK, NOT NULL)
- `user_id`: `BIGINT` (PK, NOT NULL)
- **FK**: `booking_id` -> `bookings.booking_id` (ON DELETE CASCADE)
- **FK**: `user_id` -> `users.user_id` (ON DELETE CASCADE)

## Припущення
- Організатор зустрічі завжди є користувачем системи та зберігається в таблиці users.
- Статус бронювання (status) може приймати значення на кшталт confirmed або cancelled.
- Перевірка накладання часових слотів реалізується на рівні бізнес-логіки бази даних через Exclusion constraints або блокування.

## Перевірка нормалізації (оцінка 5/5)
Схема повністю відповідає вимогам 3NF/BCNF. Усі зв'язки багато-до-багатьох винесені в окремі проміжні таблиці, транзитивні залежності відсутні.

## Рекомендації щодо індексів
- **bookings(room_id, start_time, end_time)** [BTREE]: Оптимізація перевірки перетину часових слотів для конкретної кімнати.
- **bookings(organizer_id)** [BTREE]: Швидкий пошук бронювань конкретного співробітника.
- **booking_participants(user_id)** [BTREE]: Пошук усіх зустрічей, на які запрошено певного користувача.
- *Примітка*: Для повного уникнення пересечень слотів часу в PostgreSQL рекомендується використати EXCLUDE USING gist (room_id WITH =, tstzrange(start_time, end_time) WITH &&).
- *Примітка*: При високій частоті скасування бронювань статус можна індексувати або фільтрувати додатково.

---
## SAMPLE_08 (Запит R3)
> Платформа онлайн-курсів: викладачі створюють курси з модулями й уроками, студенти записуються на курси, здають завдання та отримують оцінки.

# Схема бази даних платформи онлайн-курсів
Ця модель описує структури даних для платформи онлайн-навчання, включаючи управління користувачами (викладачами та студентами), курсами, модулями, уроками, записами на курси, завданнями та оцінками.

## Таблиці
### `users`
Зберігає інформацію про всіх користувачів системи, таких як викладачі та студенти.
- `user_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(255)` (NOT NULL)
- `role`: `VARCHAR(50)` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)

### `courses`
Містить інформацію про курси, створені викладачами.
- `course_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `description`: `TEXT`
- `instructor_id`: `BIGINT` (NOT NULL)
- `created_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `instructor_id` -> `users.user_id` (ON DELETE CASCADE)

### `modules`
Модулі, на які поділяються курси.
- `module_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `course_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `sequence_order`: `INTEGER` (NOT NULL)
- **FK**: `course_id` -> `courses.course_id` (ON DELETE CASCADE)

### `lessons`
Уроки всередині навчальних модулів.
- `lesson_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `module_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `content`: `TEXT`
- `sequence_order`: `INTEGER` (NOT NULL)
- **FK**: `module_id` -> `modules.module_id` (ON DELETE CASCADE)

### `enrollments`
Зв'язує студентів з курсами, на які вони записалися.
- `enrollment_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `student_id`: `BIGINT` (NOT NULL)
- `course_id`: `BIGINT` (NOT NULL)
- `enrolled_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `student_id` -> `users.user_id` (ON DELETE CASCADE)
- **FK**: `course_id` -> `courses.course_id` (ON DELETE CASCADE)

### `assignments`
Завдання, які призначаються в рамках уроків.
- `assignment_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `lesson_id`: `BIGINT` (NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `description`: `TEXT`
- `due_date`: `TIMESTAMP`
- **FK**: `lesson_id` -> `lessons.lesson_id` (ON DELETE CASCADE)

### `submissions`
Здані студентами роботи на завдання та їх оцінки.
- `submission_id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `assignment_id`: `BIGINT` (NOT NULL)
- `student_id`: `BIGINT` (NOT NULL)
- `content`: `TEXT` (NOT NULL)
- `submitted_at`: `TIMESTAMP` (NOT NULL)
- `grade`: `INTEGER`
- `feedback`: `TEXT`
- **FK**: `assignment_id` -> `assignments.assignment_id` (ON DELETE CASCADE)
- **FK**: `student_id` -> `users.user_id` (ON DELETE CASCADE)

## Припущення
- Користувачі зберігаються в одній таблиці users з текстовим полем role для розрізнення студентів та викладачів замість окремих таблиць.
- Завдання прив'язані безпосередньо до уроків, а не до модулів чи курсів.
- Оцінка та зворотний зв'язок є частиною таблиці submissions, що спрощує модель здачі робіт.
- Немає окремої таблиці для статусів платежів, оскільки процес оплати курсів не був детально описаний у вимогах.

## Перевірка нормалізації (оцінка 5/5)
Схема бази даних добре структурована, повністю відповідає вимогам третьої нормальної форми (3NF) та правила Бойса-Кодда (BCNF). Усі таблиці мають правильні первинні та зовнішні ключі, відсутні складені ключі з частковими залежностями або транзитивні залежності між неключовими атрибутами.

## Рекомендації щодо індексів
- **courses(instructor_id)** [BTREE]: Прискорює пошук усіх курсів, створених певним викладачем.
- **modules(course_id, sequence_order)** [BTREE]: Забезпечує ефективне сортування та вибірку модулів курсу в правильному порядку.
- **lessons(module_id, sequence_order)** [BTREE]: Дозволяє швидко отримувати уроки конкретного модуля з урахуванням послідовності.
- **enrollments(student_id, course_id)** [UNIQUE]: Гарантує унікальність запису студента на курс та оптимізує перевірку дублікатів.
- **submissions(assignment_id, student_id)** [BTREE]: Допомагає викладачам швидко знаходити роботи конкретного студента для конкретного завдання.
- *Примітка*: Таблиця submissions може швидко зростати за кількістю рядків, тому пошук неоцінених робіт вимагатиме ефективного індексування полів grade та assignment_id.
- *Примітка*: Часті перевірки прав доступу за ролями вимагатимуть індексації поля role в таблиці users для швидкого фільтрування викладачів і студентів.
- *Примітка*: Пошук курсів за назвою та повний текст уроків або описів курсів у майбутньому можуть вимагати повнотекстових індексів (GIN).

---
## SAMPLE_09 (Запит R1)
> Система онлайн-бібліотеки: читачі можуть реєструватися, брати книги на певний термін, повертати їх та залишати відгуки з оцінками.

# Схема бази даних онлайн-бібліотеки
Модель даних для онлайн-бібліотеки, що підтримує управління книгами, читачами, їхніми позиками та відгуками.

## Таблиці
### `readers`
Зберігає інформацію про зареєстрованих читачів бібліотеки.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(255)` (NOT NULL)
- `registered_at`: `TIMESTAMP` (NOT NULL)

### `books`
Містить каталог книг, доступних у бібліотеці.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `author`: `VARCHAR(255)` (NOT NULL)
- `isbn`: `VARCHAR(50)` (UNIQUE, NOT NULL)
- `total_copies`: `INTEGER` (NOT NULL)

### `loans`
Відстежує позики книг читачами, терміни видачі та повернення.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `reader_id`: `BIGINT` (NOT NULL)
- `book_id`: `BIGINT` (NOT NULL)
- `loan_date`: `TIMESTAMP` (NOT NULL)
- `due_date`: `TIMESTAMP` (NOT NULL)
- `return_date`: `TIMESTAMP`
- **FK**: `reader_id` -> `readers.id` (ON DELETE CASCADE)
- **FK**: `book_id` -> `books.id` (ON DELETE CASCADE)

### `reviews`
Зберігає відгуки та оцінки книг, залишені читачами.
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `reader_id`: `BIGINT` (NOT NULL)
- `book_id`: `BIGINT` (NOT NULL)
- `rating`: `INTEGER` (NOT NULL)
- `comment`: `TEXT`
- `created_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `reader_id` -> `readers.id` (ON DELETE CASCADE)
- **FK**: `book_id` -> `books.id` (ON DELETE CASCADE)

## Припущення
- Читач може залишати кілька відгуків на різні книги, але схема не обмежує кількість відгуків на одну й ту саму книгу від одного користувача на рівні унікальності.
- Поле return_date у таблиці loans є порожнім (NULL), доки книга не буде повернена.
- Валідація діапазону оцінок (наприклад, від 1 до 5) має виконуватися на рівні логіки додатку або через CHECK-обмеження, які не включені до базової структури.

## Перевірка нормалізації (оцінка 4/5)
Схема бази даних онлайн-бібліотеки загалом добре спроектована та перебуває на рівні 3NF. Усі основні сутності (readers, books, loans, reviews) розділені коректно, а зв'язки реалізовано через зовнішні ключі. Єдиним потенційним покращенням є винесення авторів у окрему таблицю для підтримки кількох авторів для однієї книги.
- **books (3NF)**: Атрибут author зберігається в таблиці books як рядок, що потенційно призводить до транзитивної залежності або проблем нормалізації, якщо книга має кількох авторів або якщо потрібно зберігати детальну інформацію про авторів. -> *Винести інформацію про авторів у окрему таблицю authors та зв'язати їх через проміжну таблицю book_authors.*

## Рекомендації щодо індексів
- **loans(reader_id)** [BTREE]: Прискорює пошук усіх позик конкретного читача та забезпечує ефективне каскадне видалення.
- **loans(book_id)** [BTREE]: Прискорює пошук історії позик для певної книги.
- **loans(return_date)** [BTREE]: Допомагає швидко знаходити активні (неповернені) позики, де return_date IS NULL.
- **reviews(book_id, created_at)** [BTREE]: Оптимізує вибірку відгуків для конкретної книги з сортуванням за часом їх створення.
- **books(title, author)** [BTREE]: Покращує продуктивність пошуку книг за назвою та авторами в каталозі.
- *Примітка*: Часті запити на пошук активних позик (де return_date IS NULL) потребують часткових індексів (Partial Indexes) для максимальної продуктивності.
- *Примітка*: При великій кількості відгуків агрегація середнього рейтингу для таблиці books може стати вузьким місцем, тому варто розглянути кешування рейтингу або використання матеріалізованих уявлень.
- *Примітка*: Пошук за текстом у колонці comment таблиці reviews при зростанні бази даних потребуватиме повнотекстового пошуку (Full-Text Search / GIN index), оскільки звичайні BTREE-індекси тут не допоможуть.

---
## SAMPLE_10 (Запит R1)
> Система онлайн-бібліотеки: читачі можуть реєструватися, брати книги на певний термін, повертати їх та залишати відгуки з оцінками.

# Онлайн-бібліотека
База даних для управління читачами, книгами, видачами та відгуками в онлайн-бібліотеці.

## Таблиці
### `readers`
Зберігає інформацію про зареєстрованих читачів бібліотеки
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `email`: `VARCHAR(255)` (UNIQUE, NOT NULL)
- `full_name`: `VARCHAR(255)` (NOT NULL)
- `registered_at`: `TIMESTAMP` (NOT NULL)

### `authors`
Зберігає інформацію про авторів книг
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `name`: `VARCHAR(255)` (NOT NULL)

### `books`
Зберігає інформацію про книги в каталозі бібліотеки
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `title`: `VARCHAR(255)` (NOT NULL)
- `author_id`: `BIGINT` (NOT NULL)
- `total_copies`: `INTEGER` (NOT NULL)
- **FK**: `author_id` -> `authors.id` (ON DELETE RESTRICT)

### `loans`
Фіксує видачі книг читачам та їх повернення
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `reader_id`: `BIGINT` (NOT NULL)
- `book_id`: `BIGINT` (NOT NULL)
- `borrowed_at`: `TIMESTAMP` (NOT NULL)
- `due_date`: `TIMESTAMP` (NOT NULL)
- `returned_at`: `TIMESTAMP`
- **FK**: `reader_id` -> `readers.id` (ON DELETE RESTRICT)
- **FK**: `book_id` -> `books.id` (ON DELETE RESTRICT)

### `reviews`
Містить відгуки та оцінки книг від читачів
- `id`: `BIGINT` (PK, UNIQUE, NOT NULL)
- `reader_id`: `BIGINT` (NOT NULL)
- `book_id`: `BIGINT` (NOT NULL)
- `rating`: `INTEGER` (NOT NULL)
- `comment`: `TEXT`
- `created_at`: `TIMESTAMP` (NOT NULL)
- **FK**: `reader_id` -> `readers.id` (ON DELETE CASCADE)
- **FK**: `book_id` -> `books.id` (ON DELETE CASCADE)

## Припущення
- Одна книга може мати лише одного автора для спрощення моделі (або таблиця authors репрезентує основну сутність).
- Читач може залишати лише один відгук на конкретну книгу (може бути обмежено унікальним індексом за потреби).
- Кількість примірників книг (total_copies) контролюється на рівні бізнес-логіки додатка через перевірку активних видач.

## Перевірка нормалізації (оцінка 5/5)
Схема повністю відповідає вимогам третьої нормальної форми (3NF), не містить транзитивних залежностей чи дублювання даних.

## Рекомендації щодо індексів
- **readers(email)** [UNIQUE]: Забезпечує швидкий пошук читача за унікальною електронною поштою під час аутентифікації.
- **books(author_id)** [BTREE]: Прискорює вибірку всіх книг певного автора.
- **loans(reader_id, returned_at)** [BTREE]: Дозволяє швидко знаходити активні (неповернені) книги конкретного читача.
- **reviews(book_id)** [BTREE]: Прискорює агрегацію середнього рейтингу та отримання відгуків для конкретної книги.
- *Примітка*: Запити для перевірки протермінованих книг повинні використовувати індекс по таблиці loans для поля due_date та перевірки returned_at IS NULL.
- *Примітка*: Для частих пошуків за назвою книг варто розглянути створення повнотекстового індексу (GIN) в майбутньому.
