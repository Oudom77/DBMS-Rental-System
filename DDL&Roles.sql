create database project_test;
use project_test;

create table categories (
category_id int auto_increment primary key,
category_name varchar(99) not null,
description varchar(255)
);

create table addresses (
address_id int auto_increment primary key,
country varchar(99) not null,
province varchar(99) not null,
city varchar(99) not null,
district varchar(99) not null,
street varchar(99) not null,
postal_code varchar(20)
);

create table products (
product_id int auto_increment primary key,
category_id int not null,
product_name varchar(99) not null,
stock_quantity int not null,
unit_price decimal(10,2) not null,
product_status varchar(99),

foreign key (category_id) references categories(category_id)
);

create table customers (
customer_id int auto_increment primary key,
address_id int not null,
first_name varchar(99) not null,
last_name varchar(99) not null,
dob date,
gender varchar(10),
phone_number varchar(20) unique not null,
email varchar(99),
registration_date date not null,

foreign key (address_id) references addresses(address_id)
);

create table staffs (
staff_id int auto_increment primary key,
address_id int not null,
manager_id int,
first_name varchar(99) not null,
last_name varchar(99) not null,
position varchar(99) not null,
phone_number varchar(99) unique not null,
hire_date date not null,
staff_status varchar(99) not null,
email varchar(99),

foreign key (address_id) references addresses(address_id),
foreign key (manager_id) references staffs(staff_id)
);

create table identity_cards (
card_id int auto_increment primary key,
customer_id int not null,
card_number varchar(99) unique not null,
card_type varchar(99) not null,
card_status varchar(20),
issue_date date not null,
expiry_date date not null,

foreign key (customer_id) references customers(customer_id)
);

create table rentals(
rental_id int auto_increment primary key,
staff_id int not null,
customer_id int not null,
start_date date not null,
end_date date not null,
return_date date,
total_price decimal(10,2),

foreign key (staff_id) references staffs(staff_id),
foreign key (customer_id) references customers(customer_id)
);

create table rental_items(
item_id int auto_increment primary key,
product_id int not null,
rental_id int not null,
quantity int not null,
price_per_day decimal(10,2) not null,
total_per_day decimal(10,2),

foreign key (product_id) references products(product_id),
foreign key (rental_id) references rentals(rental_id)
);

create table payments(
payment_id int auto_increment primary key,
staff_id int not null,
rental_id int not null,
payment_date datetime not null,
amount decimal(10,2) not null,
payment_method varchar(99) not null,
payment_status varchar(20) not null,

foreign key (staff_id) references staffs(staff_id),
foreign key (rental_id) references rentals(rental_id)
);

-- create users 
create user manager_1@'%' identified by 'manager123';
create user frontdesk_1@'%' identified by 'frontdesk123';
create user inventory_manager_1@'%' identified by 'inventory123';
create user accountant_1@'%' identified by 'accountant123';

-- manager: full access
grant all privileges on project_test.* to manager_1@'%';

-- frontdesk staff
grant select, insert, update on project_test.customers to frontdesk_1@'%';
grant select, insert, update on project_test.rentals to frontdesk_1@'%';
grant select, insert, update on project_test.rental_items to frontdesk_1@'%';
grant select, insert, update on project_test.identity_cards to frontdesk_1@'%';
grant select, insert, update on project_test.payments to frontdesk_1@'%';
grant select on project_test.products to frontdesk_1@'%';
grant select on project_test.staffs to frontdesk_1@'%';
grant select on project_test.addresses to frontdesk_1@'%';
grant select on project_test.categories to frontdesk_1@'%';

-- inventory manager
grant select, insert, update on project_test.customers to inventory_manager_1@'%';
grant select, insert, update on project_test.products to inventory_manager_1@'%';
grant select, insert, update on project_test.categories to inventory_manager_1@'%';
grant select on project_test.rentals to inventory_manager_1@'%';
grant select on project_test.rental_items to inventory_manager_1@'%';
grant select on project_test.staffs to inventory_manager_1@'%';
grant select on project_test.identity_cards to inventory_manager_1@'%';
grant select on project_test.payments to inventory_manager_1@'%';
grant select on project_test.addresses to inventory_manager_1@'%';

-- accountant
grant select, insert, update on project_test.payments to accountant_1@'%';
grant select on project_test.customers to accountant_1@'%';
grant select on project_test.products to accountant_1@'%';
grant select on project_test.rentals to accountant_1@'%';
grant select on project_test.rental_items to accountant_1@'%';
grant select on project_test.staffs to accountant_1@'%';
grant select on project_test.identity_cards to accountant_1@'%';
grant select on project_test.addresses to accountant_1@'%';
grant select on project_test.categories to accountant_1@'%';

flush privileges;