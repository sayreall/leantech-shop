-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 12, 2024 at 07:00 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `leantech`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin`
--

CREATE TABLE `admin` (
  `id` int(11) NOT NULL,
  `user` varchar(25) NOT NULL,
  `password` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `admin`
--

INSERT INTO `admin` (`id`, `user`, `password`) VALUES
(1, 'admin12', '32768:8:1$GjeiKrY1ZDAiuy5n$01862f7fc49cbdf368d5f0340af38d2576c3cdb15b06e6a14313d67c74119eba9ea5c9f39139f0d1a0926f10090539ee9d4b6645900bdc349207a4997a0f5004');

-- --------------------------------------------------------

--
-- Table structure for table `archived`
--

CREATE TABLE `archived` (
  `products_id` int(11) NOT NULL,
  `shop` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `category` varchar(255) NOT NULL,
  `quantity` int(5) NOT NULL,
  `discounted_price` decimal(20,2) NOT NULL,
  `price` decimal(20,2) NOT NULL,
  `stocks` int(11) NOT NULL,
  `description` text NOT NULL,
  `image` varchar(255) NOT NULL,
  `date_stamp` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cancellation`
--

CREATE TABLE `cancellation` (
  `cancel_id` int(11) NOT NULL,
  `order_id` int(11) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `shop` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `category` varchar(255) NOT NULL,
  `quantity` int(5) NOT NULL,
  `price` decimal(20,2) NOT NULL,
  `total` decimal(20,2) NOT NULL,
  `payment_id` varchar(100) NOT NULL,
  `reason` text NOT NULL,
  `cancellation_status` varchar(100) NOT NULL DEFAULT 'Pending',
  `image` varchar(255) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


--
-- Triggers `cancellation`
--
DELIMITER $$
CREATE TRIGGER `update_order_status_on_cancellation` AFTER UPDATE ON `cancellation` FOR EACH ROW BEGIN
    IF NEW.cancellation_status = 'Order Canceled' THEN
        UPDATE `order` 
        SET status = 'Cancelled',
            cancellation_requested_date = NEW.created_at,
            cancellation_updated_date = NEW.updated_at,
            cancellation_reason = NEW.reason
        WHERE order_id = NEW.order_id;
    ELSEIF NEW.cancellation_status = 'Declined' THEN
        UPDATE `order`
        SET status = 'To Ship',
            cancellation_requested_date = NEW.created_at,
            cancellation_updated_date = NEW.updated_at,
	    order_accepted_date = NEW.updated_at,
            cancellation_reason = NEW.reason
        WHERE order_id = NEW.order_id;
    END IF;
END
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `cart`
--

CREATE TABLE `cart` (
  `id` int(11) NOT NULL,
  `customer_link` int(11) DEFAULT NULL,
  `product_link` int(11) DEFAULT NULL,
  `quantity` int(11) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `comments`
--

CREATE TABLE `comments` (
  `id` int(11) NOT NULL,
  `customer_id` int(11) DEFAULT NULL,
  `product_id` int(11) DEFAULT NULL,
  `text` text DEFAULT NULL,
  `rating` int(11) DEFAULT NULL,
  `customer_name` varchar(255) DEFAULT NULL,
  `images` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `comments`
--

INSERT INTO `comments` (`id`, `customer_id`, `product_id`, `text`, `rating`, `customer_name`, `images`, `created_at`) VALUES
(45, 9, 2, 'asd123', 5, NULL, 'uploads/comments/comment_9_1733853731_464266459_9596250523727037_8918320111522251940_n.jpg', '2024-12-10 18:02:11'),
(46, 8, 11, 'wow angas', 5, NULL, 'uploads/comments/comment_8_1733855160_321741166_2987451218229049_731940468379244693_n.jpg', '2024-12-10 18:26:00'),
(47, 8, 7, 'hm', 5, NULL, NULL, '2024-12-10 18:26:47'),
(48, 8, 3, 'burat', 5, NULL, NULL, '2024-12-10 18:27:04'),
(49, 8, 2, 'asd123', 2, NULL, NULL, '2024-12-11 17:06:29'),
(50, 8, 11, 'asd123', 5, NULL, NULL, '2024-12-12 05:04:14'),
(51, 8, 11, 'aw', 1, NULL, NULL, '2024-12-12 05:04:25');

-- --------------------------------------------------------

--
-- Table structure for table `customer`
--

CREATE TABLE `customer` (
  `id` int(11) NOT NULL,
  `email` varchar(100) NOT NULL,
  `username` varchar(100) NOT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `billing_address` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL,
  `date_joined` datetime NOT NULL DEFAULT current_timestamp(),
  `is_seller` tinyint(1) DEFAULT 0,
  `banned` tinyint(4) NOT NULL,
  `profile_image` varchar(255) DEFAULT NULL,
  `is_google_user` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customer`
--

INSERT INTO `customer` (`id`, `email`, `username`, `password_hash`, `billing_address`, `date_joined`, `is_seller`, `banned`, `profile_image`, `is_google_user`, `created_at`) VALUES
(1, 'teru@gmail.com', 'teru', 'pbkdf2:sha256:600000$SMqLMHxO75RaYHIG$cc833354c9482b84586f997328e62ccd53c504b7012d75ac2b367cb426356476', '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"9456709730\", \"email\": \"4teru@gmail.com\"}', '2024-10-20 11:39:59', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(3, 'weru@gmail.com', 'weru', 'pbkdf2:sha256:600000$69CPo4waHUS84TJ9$21ee6340f933bf32bd45ad85b7d8b70e0ce2d4a24bea5563512481e10dc5b43b', '{\"email\": \"beru@gmail.com\", \"phone\": \"09456709730\", \"first_name\": \"beru\", \"last_name\": \"weru\", \"street\": \"J. Coronado\", \"province\": \"Cavite\", \"city\": \"Naic\", \"barangay\": \"Makina\", \"postcode\": \"4002\"}', '2024-10-20 21:57:40', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(4, 'weaz@gmail.com', 'weaz', 'pbkdf2:sha256:600000$Awu4BnAQll12DhRQ$a466cf430b107a2e56eef6ac8d5bb41e6d37b4dadc7eca426d15a3bbdeb926c9', '', '2024-10-29 07:46:40', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(5, '4null@gmail.com', 'null', 'pbkdf2:sha256:600000$ZmyUh8epfOOE9kw2$c5da7dff52d20a8cdc3e114e2c762e16f5caa5c851b24a5f0c23098dcfdfa0fe', NULL, '2024-11-08 02:07:02', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(6, 'roms@gmail.com', 'roms', 'pbkdf2:sha256:600000$zw6AvmwJZskPT35v$ff9d011dd042828103d7cd02265fc72d9b63f802ea3d266d7c8e10e2c252748e', NULL, '2024-11-08 07:32:58', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(7, 'berosaprince@gmail.com', 'icedteru', 'pbkdf2:sha256:600000$UapsBBn3W7mrPtb0$22ae962a7ca3efbac708b4bd42665a14166cf76591b20fbd03f0a97843b1f51e', '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-11-10 08:38:57', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(8, 'icedteru@gmail.com', 'teruiced', 'pbkdf2:sha256:600000$lBqpC5tVRGC3X8dt$4df29e6cbe3a6975c0adc7a89de8d8baab7ac819a92fec1aa08d046fba9f370e', '{\"email\": \"icedteru@gmail.com\", \"phone\": \"09456709730\", \"first_name\": \"iced\", \"last_name\": \"weru\", \"street\": \"Aquino\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"barangay\": \"Santo Angel Norte\", \"postcode\": \"4009\"}', '2024-11-11 12:24:01', 0, 0, '321741166_2987451218229049_731940468379244693_n.jpg', 0, '2024-12-11 18:33:40'),
(9, 'cyrilsanantonio19@gmail.com', 'cyrilsanantonio', 'pbkdf2:sha256:600000$LfA2bVMNqRkX3WaK$e7b9755d5dd82e354356f4ef5ad73cb34190a92b9854530202b7a92a742b0559', '{\"first_name\": \"John Cyril\", \"last_name\": \"San Antonio\", \"province\": \"Laguna\", \"city\": \"Kalayaan\", \"postcode\": \"4015\", \"barangay\": \"Longos\", \"street\": \"1069 Zone 1 Purok 1A Real St.\", \"phone\": \"09505960921\", \"email\": \"cyrilsanantonio19@gmail.com\"}', '2024-12-07 05:07:39', 0, 0, '464266459_9596250523727037_8918320111522251940_n.jpg', 0, '2024-12-11 18:33:40'),
(10, 'cy21@gmail.com', 'adminpldt', 'pbkdf2:sha256:600000$EUB9aahzfMT3HJdj$6c0b2892d38a2deb30b52a8d785c515a4ff494edfc7239e464fd516037e53bf8', NULL, '2024-12-08 04:55:46', 0, 0, NULL, 0, '2024-12-11 18:33:40'),
(11, 'asd123@gmail.com', 'admin', 'pbkdf2:sha256:600000$qgjB2BD4x13iHNOX$c3af2f0bc0889d0842187bf3f2d81f9d16557c370776861050be4cb561226f97', NULL, '2024-12-09 16:01:34', 0, 0, 'lenovo_diagnotic.jpg', 0, '2024-12-11 18:33:40'),
(12, 'cyrilsanantonio34@gmail.com', 'cy', 'pbkdf2:sha256:600000$Yos3XM0UkPI8c65P$9085d81b3c3a4d704d96c5a3e51e49d468b37a3c521f3bdd25f65d3a190e31bb', NULL, '2024-12-11 18:39:21', 0, 0, NULL, 0, '2024-12-11 18:39:21');

-- --------------------------------------------------------

--
-- Table structure for table `messages`
--

CREATE TABLE `messages` (
  `id` int(11) NOT NULL,
  `sender_id` int(11) NOT NULL,
  `receiver_id` int(11) NOT NULL,
  `content` text NOT NULL,
  `timestamp` datetime DEFAULT current_timestamp(),
  `is_read` tinyint(1) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `messages`
--

INSERT INTO `messages` (`id`, `sender_id`, `receiver_id`, `content`, `timestamp`, `is_read`) VALUES
(1, 8, 9, 'bading', '2024-12-07 13:07:59', 0),
(2, 8, 9, 'asd', '2024-12-07 13:14:08', 0),
(3, 9, 8, 'asd', '2024-12-07 13:14:37', 0),
(4, 9, 8, 'asd', '2024-12-07 13:14:38', 0),
(5, 8, 9, 'bading ka talaga', '2024-12-07 15:14:54', 0),
(6, 9, 8, 'asd', '2024-12-07 15:15:20', 0),
(7, 9, 8, 'asd', '2024-12-07 15:15:22', 0),
(8, 9, 8, 'asd', '2024-12-07 15:15:22', 0),
(9, 9, 8, 'assd', '2024-12-07 15:15:23', 0),
(10, 9, 8, 'assd', '2024-12-07 15:15:24', 0),
(11, 9, 8, 'asd', '2024-12-07 15:15:25', 0),
(12, 9, 8, 'asd', '2024-12-07 15:15:25', 0),
(13, 9, 8, 'assd', '2024-12-07 15:15:25', 0),
(14, 9, 8, 'aad', '2024-12-07 15:15:26', 0),
(15, 9, 8, 'bonak', '2024-12-08 23:49:39', 0);

-- --------------------------------------------------------

--
-- Table structure for table `notifications`
--

CREATE TABLE `notifications` (
  `id` int(11) NOT NULL,
  `recipient_id` int(11) NOT NULL,
  `recipient_type` enum('customer','seller') NOT NULL,
  `order_id` int(11) DEFAULT NULL,
  `message` varchar(255) NOT NULL,
  `notification_type` varchar(50) NOT NULL,
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `notifications`
--

INSERT INTO `notifications` (`id`, `recipient_id`, `recipient_type`, `order_id`, `message`, `notification_type`, `is_read`, `created_at`) VALUES
(1, 8, 'seller', 62, 'Your Iphone 16 pro 256GB was purchased by teruiced. Quantity: 1, Total: PHP 1,800.00', 'product_sold', 0, '2024-12-01 00:29:00'),
(2, 8, 'seller', NULL, 'Your sales for today have reached PHP 7,200.00. Keep up the great work!', 'income_update', 0, '2024-12-01 00:29:00'),
(3, 8, 'seller', 63, 'Your Iphone 16 pro 256GB was purchased by teruiced. Quantity: 1, Total: PHP 1,800.00', 'product_sold', 0, '2024-12-01 00:31:55'),
(4, 8, 'seller', NULL, 'Your sales for today have reached PHP 9,000.00. Keep up the great work!', 'income_update', 0, '2024-12-01 00:31:55'),
(5, 8, 'customer', 63, 'Your order has been confirmed and is being prepared.', 'status_update', 1, '2024-12-01 00:32:53'),
(6, 8, 'seller', 64, 'New order received for Iphone 16 pro 256GB from teruiced. Amount: PHP 1,800.00', 'new_order', 0, '2024-12-01 00:44:26'),
(7, 8, 'customer', 64, 'Order placed successfully for Iphone 16 pro 256GB', 'order_confirmation', 1, '2024-12-01 00:44:26'),
(8, 8, 'seller', NULL, 'Your sales for today have reached PHP 10,800.00. Keep up the great work!', 'income_update', 0, '2024-12-01 00:44:26'),
(9, 8, 'seller', 65, 'New order received for Iphone 16 pro 256GB from teruiced. Amount: PHP 1,800.00', 'new_order', 1, '2024-12-01 00:45:14'),
(10, 8, 'customer', 65, 'Order placed successfully for Iphone 16 pro 256GB', 'order_confirmation', 1, '2024-12-01 00:45:14'),
(11, 8, 'seller', NULL, 'Your sales for today have reached PHP 12,600.00. Keep up the great work!', 'income_update', 0, '2024-12-01 00:45:14'),
(12, 8, 'customer', 65, 'Your order has been confirmed and is being prepared.', 'status_update', 1, '2024-12-01 00:47:47'),
(13, 8, 'customer', 65, 'Your order has been picked up by our courier.', 'status_update', 1, '2024-12-01 00:49:11'),
(14, 8, 'customer', 65, 'Your order has arrived at our logistics hub.', 'status_update', 1, '2024-12-01 00:49:36'),
(15, 8, 'customer', 65, 'Your order is out for delivery.', 'status_update', 1, '2024-12-01 00:49:50'),
(16, 8, 'customer', 65, 'Your order has been delivered. Thank you for shopping!', 'status_update', 1, '2024-12-01 00:49:55'),
(17, 8, 'seller', 66, 'New order #66 received from teruiced for Iphone 16 pro 256GB. Amount: PHP 1,800.00', 'new_order', 0, '2024-12-01 01:01:01'),
(18, 8, 'seller', 66, 'Product sold! Iphone 16 pro 256GB - 1 unit(s) for PHP 1,800.00', 'product_sold', 0, '2024-12-01 01:01:01'),
(19, 8, 'seller', 66, 'Income updated: Total earnings PHP 19,800.00', 'income_update', 0, '2024-12-01 01:01:01'),
(20, 8, 'customer', 66, 'Order #66 placed successfully for Iphone 16 pro 256GB from WeruTech', 'order_confirmation', 1, '2024-12-01 01:01:01'),
(21, 8, 'seller', NULL, 'Low stock alert: Iphone 16 pro 256GB has only 3 units remaining', 'low_stock', 0, '2024-12-01 01:01:01'),
(22, 8, 'seller', 67, 'New order #67 received from teruiced for Iphone 16 pro 256GB. Amount: PHP 1,800.00', 'new_order', 1, '2024-12-01 01:05:42'),
(23, 8, 'seller', 67, 'Product sold! Iphone 16 pro 256GB - 1 unit(s) for PHP 1,800.00', 'product_sold', 0, '2024-12-01 01:05:42'),
(24, 8, 'seller', 67, 'Income updated: Total earnings PHP 21,600.00', 'income_update', 1, '2024-12-01 01:05:42'),
(25, 8, 'customer', 67, 'Order #67 placed successfully for Iphone 16 pro 256GB from WeruTech', 'order_confirmation', 1, '2024-12-01 01:05:42'),
(26, 8, 'seller', NULL, 'Low stock alert: Iphone 16 pro 256GB has only 2 units remaining', 'low_stock', 0, '2024-12-01 01:05:42'),
(27, 8, 'seller', 68, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 0, '2024-12-01 01:11:34'),
(28, 8, 'seller', 68, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 0, '2024-12-01 01:11:34'),
(29, 8, 'seller', 68, 'Your total earnings have been updated to PHP 23,400.00', 'income_update', 0, '2024-12-01 01:11:34'),
(30, 8, 'seller', NULL, 'Iphone 16 pro 256GB is running low on stock! Only 1 units remaining.', 'low_stock', 0, '2024-12-01 01:11:34'),
(31, 8, 'seller', 69, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 1, '2024-12-01 01:15:52'),
(32, 8, 'seller', 69, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 0, '2024-12-01 01:15:52'),
(33, 8, 'seller', 69, 'Your total earnings have been updated to PHP 25,200.00', 'income_update', 0, '2024-12-01 01:15:52'),
(34, 8, 'seller', NULL, 'Iphone 16 pro 256GB is running low on stock! Only 0 units remaining.', 'low_stock', 0, '2024-12-01 01:15:52'),
(35, 8, 'seller', 70, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 0, '2024-12-01 02:38:49'),
(36, 8, 'seller', 70, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 1, '2024-12-01 02:38:49'),
(37, 8, 'seller', 70, 'Your total earnings have been updated to PHP 27,000.00', 'income_update', 1, '2024-12-01 02:38:49'),
(38, 8, 'customer', 70, 'Your order has been confirmed and is being prepared.', 'status_update', 1, '2024-12-01 02:39:12'),
(39, 8, 'seller', 71, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 0, '2024-12-01 06:03:27'),
(40, 8, 'seller', 71, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 0, '2024-12-01 06:03:27'),
(41, 8, 'seller', 71, 'Your total earnings have been updated to PHP 28,800.00', 'income_update', 0, '2024-12-01 06:03:27'),
(42, 8, 'customer', 72, 'Your order has been placed and is being processed', 'status_update', 1, '2024-12-01 06:10:04'),
(43, 8, 'seller', 72, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 0, '2024-12-01 06:10:04'),
(44, 8, 'seller', 72, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 0, '2024-12-01 06:10:04'),
(45, 8, 'seller', 72, 'Your total earnings have been updated to PHP 27,000.00', 'income_update', 0, '2024-12-01 06:10:04'),
(46, 8, 'customer', 72, 'Your order has been confirmed and is being prepared.', 'status_update', 1, '2024-12-01 06:11:11'),
(47, 8, 'customer', 72, 'Your order has been picked up by our courier.', 'status_update', 1, '2024-12-01 06:11:54'),
(48, 8, 'customer', 72, 'Your order has arrived at our logistics hub.', 'status_update', 1, '2024-12-01 06:12:28'),
(49, 8, 'customer', 72, 'Your order is out for delivery.', 'status_update', 1, '2024-12-01 06:12:59'),
(50, 8, 'customer', 72, 'Your order has been delivered. Thank you for shopping!', 'status_update', 1, '2024-12-01 06:13:15'),
(51, 8, 'customer', 73, 'Your order has been placed and is being processed', 'status_update', 1, '2024-12-01 06:36:36'),
(52, 8, 'seller', 73, 'New order received for Iphone 16 pro 256GB (1 units) from teruiced. Total: PHP 1,800.00', 'new_order', 1, '2024-12-01 06:36:36'),
(53, 8, 'seller', 73, 'Successfully sold 1 unit(s) of Iphone 16 pro 256GB for PHP 1,800.00', 'product_sold', 0, '2024-12-01 06:36:36'),
(54, 8, 'seller', 73, 'Your total earnings have been updated to PHP 28,800.00', 'income_update', 1, '2024-12-01 06:36:36'),
(55, 8, 'customer', 73, 'Your order is confirmed', 'status_update', 1, '2024-12-01 06:37:14'),
(56, 8, 'customer', 73, 'Your order has been picked up by our courier', 'status_update', 1, '2024-12-01 06:42:48'),
(57, 8, 'customer', 73, 'Your order has arrived at our logistics hub', 'status_update', 1, '2024-12-01 06:43:34'),
(58, 8, 'customer', 73, 'Your order is out for delivery', 'status_update', 1, '2024-12-01 06:43:58'),
(59, 8, 'customer', 73, 'Your order has been delivered', 'status_update', 1, '2024-12-01 06:44:21'),
(60, 8, 'customer', 71, 'Your order is confirmed', 'status_update', 1, '2024-12-01 14:18:28'),
(61, 8, 'customer', 63, 'Your order has been picked up by our courier', 'status_update', 0, '2024-12-01 14:20:23'),
(62, 8, 'customer', 71, 'Your order has been picked up by our courier', 'status_update', 0, '2024-12-01 14:56:51'),
(63, 8, 'customer', 70, 'Your order has been picked up by our courier', 'status_update', 0, '2024-12-01 14:57:03'),
(64, 8, 'customer', 71, 'Your order is out for delivery', 'status_update', 0, '2024-12-01 14:57:33'),
(65, 8, 'customer', 78, 'Your order has been placed and is being processed', 'status_update', 1, '2024-12-03 13:49:33'),
(66, 8, 'seller', 78, 'New order received for Iphone 16 pro 256GB (3 units) from teruiced. Total: PHP 5,400.00', 'new_order', 0, '2024-12-03 13:49:33'),
(67, 8, 'seller', 78, 'Successfully sold 3 unit(s) of Iphone 16 pro 256GB for PHP 5,400.00', 'product_sold', 0, '2024-12-03 13:49:33'),
(68, 8, 'seller', 78, 'Your total earnings have been updated to PHP 34,200.00', 'income_update', 0, '2024-12-03 13:49:33'),
(69, 8, 'seller', NULL, 'Iphone 16 pro 256GB is running low on stock! Only 3 units remaining.', 'low_stock', 0, '2024-12-03 13:49:33'),
(70, 8, 'customer', 78, 'Your order is confirmed', 'status_update', 0, '2024-12-03 13:49:57'),
(71, 8, 'customer', 78, 'Your order has been picked up by our courier', 'status_update', 0, '2024-12-03 13:50:04'),
(72, 8, 'customer', 78, 'Your order has arrived at our logistics hub', 'status_update', 0, '2024-12-03 13:50:37'),
(73, 8, 'customer', 78, 'Your order is out for delivery', 'status_update', 0, '2024-12-03 13:51:59'),
(74, 8, 'customer', 78, 'Your order has been delivered', 'status_update', 0, '2024-12-03 13:52:24'),
(75, 8, 'customer', 64, 'Your order is confirmed', 'status_update', 0, '2024-12-08 13:14:48'),
(76, 9, 'customer', 79, 'Your order has been placed and is being processed', 'status_update', 1, '2024-12-08 13:15:35'),
(77, 8, 'seller', 79, 'New order received for Acer (1 units) from cyrilsanantonio. Total: PHP 2,000.00', 'new_order', 0, '2024-12-08 13:15:35'),
(78, 8, 'seller', 79, 'Successfully sold 1 unit(s) of Acer for PHP 2,000.00', 'product_sold', 0, '2024-12-08 13:15:35'),
(79, 8, 'seller', 79, 'Your total earnings have been updated to PHP 36,200.00', 'income_update', 0, '2024-12-08 13:15:35'),
(80, 9, 'customer', 79, 'Your order is confirmed', 'status_update', 1, '2024-12-08 13:16:29'),
(81, 9, 'customer', 79, 'Your order has been picked up by our courier', 'status_update', 1, '2024-12-08 13:17:09'),
(82, 9, 'customer', 79, 'Your order is out for delivery', 'status_update', 1, '2024-12-08 13:17:29');

-- --------------------------------------------------------

--
-- Table structure for table `order`
--

CREATE TABLE `order` (
  `order_id` int(11) NOT NULL,
  `quantity` int(11) NOT NULL,
  `price` float NOT NULL,
  `status` varchar(50) NOT NULL,
  `payment_method` varchar(50) NOT NULL,
  `customer_link` int(11) DEFAULT NULL,
  `product_link` int(11) DEFAULT NULL,
  `shipping_details` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`shipping_details`)),
  `placed_order_date` datetime DEFAULT NULL,
  `order_accepted_date` datetime DEFAULT NULL,
  `order_picked_up_by_courier_date` datetime DEFAULT NULL,
  `order_arrived_at_logistics_date` datetime DEFAULT NULL,
  `order_fordelivery_date` datetime DEFAULT NULL,
  `completed_at` datetime DEFAULT NULL,
  `cancellation_requested_date` datetime DEFAULT NULL,
  `cancellation_updated_date` datetime DEFAULT NULL,
  `cancellation_reason` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `order`
--

INSERT INTO `order` (`order_id`, `quantity`, `price`, `status`, `payment_method`, `customer_link`, `product_link`, `shipping_details`, `placed_order_date`, `order_accepted_date`, `order_picked_up_by_courier_date`, `order_arrived_at_logistics_date`, `order_fordelivery_date`, `completed_at`) VALUES
(1, 1, 1100, 'To Ship', 'Cash on Delivery', 4, NULL, '{\"first_name\": \"wea\", \"last_name\": \"tudd\", \"province\": \"043400000\", \"city\": \"043426000\", \"postcode\": \"4009\", \"barangay\": \"043426025\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"weaz@gmail.com\"}', NULL, '2024-11-09 11:08:00', NULL, NULL, NULL, NULL),
(2, 1, 1100, 'For Delivery', 'Cash on Delivery', 4, NULL, '{\"first_name\": \"wea\", \"last_name\": \"tudd\", \"province\": \"020900000\", \"city\": \"020905000\", \"postcode\": \"4231\", \"barangay\": \"020905004\", \"street\": \"Aquaino\", \"phone\": \"09456709730\", \"email\": \"weaz@gmail.com\"}', NULL, '2024-11-09 11:08:08', '2024-11-09 11:08:14', '2024-11-09 11:08:33', '0000-00-00 00:00:00', NULL),
(3, 1, 350, 'To Ship', 'Cash on Delivery', 4, NULL, '{\"first_name\": \"wea\", \"last_name\": \"tudd\", \"province\": \"020900000\", \"city\": \"020905000\", \"postcode\": \"4231\", \"barangay\": \"020905004\", \"street\": \"Aquaino\", \"phone\": \"09456709730\", \"email\": \"weaz@gmail.com\"}', NULL, '2024-11-08 15:00:12', '2024-11-08 15:00:04', NULL, NULL, NULL),
(4, 4, 400, 'Shipped', 'Cash on Delivery', 4, NULL, '{\"first_name\": \"wea\", \"last_name\": \"tudd\", \"province\": \"020900000\", \"city\": \"020905000\", \"postcode\": \"4231\", \"barangay\": \"020905004\", \"street\": \"Aquaino\", \"phone\": \"09456709730\", \"email\": \"weaz@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(5, 2, 1100, 'Shipped', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"weru\", \"last_name\": \"teru\", \"province\": \"043400000\", \"city\": \"043426000\", \"postcode\": \"4009\", \"barangay\": \"043426025\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"4weru@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(6, 1, 1100, 'Completed', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"Teru\", \"last_name\": \"Weru\", \"province\": \"050500000\", \"city\": \"050518000\", \"postcode\": \"4009\", \"barangay\": \"050518019\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"a@gmail.com\"}', NULL, '2024-11-09 10:21:43', '2024-11-09 10:21:50', '2024-11-09 10:45:24', '0000-00-00 00:00:00', '2024-11-10 13:08:59'),
(7, 1, 350, 'To Ship', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"Nikko\", \"last_name\": \"Virtudez\", \"province\": \"043400000\", \"city\": \"043417000\", \"postcode\": \"4002\", \"barangay\": \"043417035\", \"street\": \"J. Coronado\", \"phone\": \"09467165759\", \"email\": \"nkko.virtudez@gmail.com\"}', NULL, '2024-11-08 15:16:25', '2024-11-08 15:16:18', NULL, NULL, NULL),
(8, 1, 1100, 'For Delivery', 'Cash on Delivery', NULL, NULL, '{\"first_name\": \"yuki\", \"last_name\": \"non\", \"province\": \"043400000\", \"city\": \"043426000\", \"postcode\": \"4009\", \"barangay\": \"043426025\", \"street\": \"Aquino\", \"phone\": \"09467165759\", \"email\": \"yukinon@gmail.com\"}', NULL, '2024-11-09 11:09:40', '2024-11-09 11:09:46', '2024-11-09 11:09:52', '0000-00-00 00:00:00', NULL),
(9, 1, 350, 'Picked up by Courier', 'Cash on Delivery', NULL, NULL, '{\"first_name\": \"yuki\", \"last_name\": \"Virtudez\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"4teru@gmail.com\"}', NULL, '2024-11-08 15:23:28', '2024-11-09 10:45:13', '2024-11-08 15:23:41', '0000-00-00 00:00:00', NULL),
(10, 2, 350, 'Shipped', 'Cash on Delivery', 1, NULL, '{\"first_name\": \"Teru\", \"last_name\": \"tudd\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"4teru@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(11, 1, 350, 'Shipped', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"Nikko\", \"last_name\": \"Virtudez\", \"province\": \"Pampanga\", \"city\": \"Mabalacat City\", \"postcode\": \"4001\", \"barangay\": \"Santa Ines\", \"street\": \"Aquino\", \"phone\": \"09467165759\", \"email\": \"nikko@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(12, 2, 350, 'To Ship', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"Teru\", \"last_name\": \"Weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"weru@gmail.com\"}', NULL, '2024-11-09 10:21:30', NULL, NULL, NULL, NULL),
(13, 1, 350, 'Picked up by Courier', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"Teru\", \"last_name\": \"tudd\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"weru@gmail.com\"}', NULL, '2024-11-09 10:57:00', '2024-11-09 10:57:15', NULL, NULL, NULL),
(14, 2, 350, 'Completed', 'Cash on Delivery', NULL, NULL, '{\"first_name\": \"yuki\", \"last_name\": \"hun\", \"province\": \"Bohol\", \"city\": \"Cortes\", \"postcode\": \"4231\", \"barangay\": \"Rosario\", \"street\": \"J. Coronado\", \"phone\": \"09123458921\", \"email\": \"4yuki@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(15, 1, 350, 'Completed', 'Cash on Delivery', NULL, NULL, '{\"first_name\": \"yuki\", \"last_name\": \"hun\", \"province\": \"Bohol\", \"city\": \"Cortes\", \"postcode\": \"4231\", \"barangay\": \"Rosario\", \"street\": \"J. Coronado\", \"phone\": \"09123458921\", \"email\": \"4yuki@gmail.com\"}', NULL, NULL, NULL, NULL, NULL, NULL),
(16, 2, 350, 'Picked up by Courier', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"beru\", \"last_name\": \"weru\", \"province\": \"Cavite\", \"city\": \"Naic\", \"postcode\": \"4002\", \"barangay\": \"Makina\", \"street\": \"J. Coronado\", \"phone\": \"09456709730\", \"email\": \"beru@gmail.com\"}', NULL, '2024-11-08 15:19:30', '2024-11-09 11:52:04', NULL, NULL, NULL),
(17, 1, 350, 'Completed', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"beru\", \"last_name\": \"weru\", \"province\": \"Cavite\", \"city\": \"Naic\", \"postcode\": \"4002\", \"barangay\": \"Makina\", \"street\": \"J. Coronado\", \"phone\": \"09456709730\", \"email\": \"beru@gmail.com\"}', NULL, '2024-11-08 15:35:51', '2024-11-09 11:11:22', '2024-11-09 11:11:54', '0000-00-00 00:00:00', '2024-11-10 08:52:47'),
(20, 1, 400, 'Completed', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"beru\", \"last_name\": \"weru\", \"province\": \"Cavite\", \"city\": \"Naic\", \"postcode\": \"4002\", \"barangay\": \"Makina\", \"street\": \"J. Coronado\", \"phone\": \"09456709730\", \"email\": \"beru@gmail.com\"}', '2024-11-09 17:33:45', '2024-11-09 17:58:11', '2024-11-09 17:58:23', '2024-11-10 06:08:49', '0000-00-00 00:00:00', '2024-11-10 08:42:06'),
(21, 1, 123, 'Completed', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"beru\", \"last_name\": \"weru\", \"province\": \"Cavite\", \"city\": \"Naic\", \"postcode\": \"4002\", \"barangay\": \"Makina\", \"street\": \"J. Coronado\", \"phone\": \"09456709730\", \"email\": \"beru@gmail.com\"}', '2024-11-10 05:39:42', '2024-11-10 05:44:18', '2024-11-10 05:52:40', '2024-11-10 06:46:28', '2024-11-10 06:46:47', '2024-11-10 08:39:57'),
(22, 1, 350, 'Completed', 'Cash on Delivery', 1, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"9456709730\", \"email\": \"4teru@gmail.com\"}', '2024-11-10 09:42:56', '2024-11-10 09:43:18', '2024-11-10 09:43:37', '2024-11-10 09:44:54', '2024-11-10 09:45:23', '2024-11-10 09:46:02'),
(23, 1, 123, 'Completed', 'Cash on Delivery', 1, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"9456709730\", \"email\": \"4teru@gmail.com\"}', '2024-11-10 10:09:34', '2024-11-10 10:09:52', '2024-11-10 10:10:10', '2024-11-10 10:10:23', '2024-11-10 10:10:44', '2024-11-10 10:21:22'),
(24, 1, 400, 'Completed', 'Cash on Delivery', 1, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"9456709730\", \"email\": \"4teru@gmail.com\"}', '2024-11-10 10:45:50', '2024-11-10 10:46:06', '2024-11-10 10:46:21', '2024-11-10 10:46:33', '2024-11-10 10:46:49', '2024-11-10 10:47:08'),
(25, 1, 1100, 'Completed', 'Cash on Delivery', 1, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"9456709730\", \"email\": \"4teru@gmail.com\"}', '2024-11-10 10:52:37', '2024-11-10 10:52:56', '2024-11-10 10:53:16', '2024-11-10 10:53:27', '2024-11-10 10:53:40', '2024-11-10 10:53:51'),
(26, 1, 350, 'Completed', 'Cash on Delivery', 3, NULL, '{\"first_name\": \"beru\", \"last_name\": \"weru\", \"province\": \"Cavite\", \"city\": \"Naic\", \"postcode\": \"4002\", \"barangay\": \"Makina\", \"street\": \"J. Coronado\", \"phone\": \"09456709730\", \"email\": \"beru@gmail.com\"}', '2024-11-11 11:26:54', '2024-11-11 11:27:21', '2024-11-11 11:27:46', '2024-11-11 11:28:19', '2024-11-11 11:28:52', '2024-11-11 11:34:01'),
(27, 1, 350, 'Completed', 'Cash on Delivery', 7, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-11-11 12:42:16', '2024-11-11 12:44:59', '2024-11-11 12:45:25', '2024-11-11 12:46:08', '2024-11-11 12:46:25', '2024-11-11 12:46:39'),
(28, 1, 350, 'Pending', 'Cash on Delivery', 7, NULL, '{\"first_name\": \"iced\", \"last_name\": \"teru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-11-11 15:44:31', NULL, NULL, NULL, NULL, NULL),
(58, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-11-30 20:27:41', '2024-11-30 20:28:47', '2024-11-30 20:28:53', NULL, '2024-11-30 20:28:58', '2024-11-30 20:29:08'),
(59, 1, 1800, 'Picked up by Courier', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 05:15:58', '2024-12-01 05:40:46', '2024-12-01 05:40:52', NULL, NULL, NULL),
(60, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 05:39:47', '2024-12-01 05:41:16', '2024-12-01 05:41:21', '2024-12-01 05:41:28', '2024-12-01 05:41:37', '2024-12-01 05:41:52'),
(61, 1, 1800, 'For Delivery', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 07:52:37', '2024-12-01 07:54:48', '2024-12-01 07:54:51', NULL, '2024-12-01 07:55:05', NULL),
(62, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 08:29:00', '2024-12-01 08:30:06', '2024-12-01 08:30:16', NULL, '2024-12-01 08:30:25', '2024-12-01 08:30:42'),
(63, 1, 1800, 'Picked up by Courier', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 08:31:55', '2024-12-01 08:32:53', '2024-12-01 22:20:23', NULL, NULL, NULL),
(64, 1, 1800, 'To Ship', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 08:44:26', '2024-12-08 21:14:48', NULL, NULL, NULL, NULL),
(65, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 08:45:14', '2024-12-01 08:47:47', '2024-12-01 08:49:11', '2024-12-01 08:49:36', '2024-12-01 08:49:50', '2024-12-01 08:49:55'),
(66, 1, 1800, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 09:01:01', NULL, NULL, NULL, NULL, NULL),
(67, 1, 1800, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 09:05:42', NULL, NULL, NULL, NULL, NULL),
(68, 1, 1800, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 09:11:34', NULL, NULL, NULL, NULL, NULL),
(69, 1, 1800, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 09:15:52', NULL, NULL, NULL, NULL, NULL),
(70, 1, 1800, 'Picked up by Courier', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 10:38:49', '2024-12-01 10:39:12', '2024-12-01 22:57:03', NULL, NULL, NULL),
(71, 1, 1800, 'For Delivery', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 14:03:27', '2024-12-01 22:18:28', '2024-12-01 22:56:51', NULL, '2024-12-01 22:57:33', NULL),
(72, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 14:10:04', '2024-12-01 14:11:11', '2024-12-01 14:11:54', '2024-12-01 14:12:28', '2024-12-01 14:12:59', '2024-12-01 14:13:15'),
(73, 1, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 14:36:36', '2024-12-01 14:37:14', '2024-12-01 14:42:48', '2024-12-01 14:43:34', '2024-12-01 14:43:58', '2024-12-01 14:44:21'),
(74, 3, 1100, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 22:17:49', NULL, NULL, NULL, NULL, NULL),
(75, 1, 400, 'Pending', 'Cash on Delivery', 8, NULL, '{\"first_name\": \"iced\", \"last_name\": \"weru\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\", \"phone\": \"09456709730\", \"email\": \"icedteru@gmail.com\"}', '2024-12-01 22:17:49', NULL, NULL, NULL, NULL, NULL),
(76, 9, 400, 'Pending', 'Cash on Delivery', 8, NULL, '{\"email\": \"icedteru@gmail.com\", \"phone\": \"09456709730\", \"first_name\": \"iced\", \"last_name\": \"weru\", \"street\": \"Aquino\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"barangay\": \"Santo Angel Norte\", \"postcode\": \"4009\"}', '2024-12-03 21:47:27', NULL, NULL, NULL, NULL, NULL),
(77, 1, 123, 'Pending', 'Cash on Delivery', 8, NULL, '{\"email\": \"icedteru@gmail.com\", \"phone\": \"09456709730\", \"first_name\": \"iced\", \"last_name\": \"weru\", \"street\": \"Aquino\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"barangay\": \"Santo Angel Norte\", \"postcode\": \"4009\"}', '2024-12-03 21:48:33', NULL, NULL, NULL, NULL, NULL),
(78, 3, 1800, 'Completed', 'Cash on Delivery', 8, NULL, '{\"email\": \"icedteru@gmail.com\", \"phone\": \"09456709730\", \"first_name\": \"iced\", \"last_name\": \"weru\", \"street\": \"Aquino\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"barangay\": \"Santo Angel Norte\", \"postcode\": \"4009\"}', '2024-12-03 21:49:33', '2024-12-03 21:49:57', '2024-12-03 21:50:04', '2024-12-03 21:50:37', '2024-12-03 21:51:59', '2024-12-03 21:52:24'),
(79, 1, 2000, 'For Delivery', 'Cash on Delivery', 9, NULL, '{\"first_name\": \"John Cyril\", \"last_name\": \"San Antonio\", \"province\": \"Laguna\", \"city\": \"Kalayaan\", \"postcode\": \"4015\", \"barangay\": \"Longos\", \"street\": \"1069 Zone 1 Purok 1A Real St.\", \"phone\": \"09505960921\", \"email\": \"cyrilsanantonio19@gmail.com\"}', '2024-12-08 21:15:35', '2024-12-08 21:16:29', '2024-12-08 21:17:09', NULL, '2024-12-08 21:17:29', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `otp`
--

CREATE TABLE `otp` (
  `id` int(11) NOT NULL,
  `email` varchar(255) NOT NULL,
  `otp_code` varchar(6) NOT NULL,
  `purpose` varchar(50) NOT NULL DEFAULT 'generic',
  `expiry` datetime NOT NULL,
  `used` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `attempts` int(11) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `otp`
--

INSERT INTO `otp` (`id`, `email`, `otp_code`, `purpose`, `expiry`, `used`, `created_at`, `attempts`) VALUES
(41, 'icedteru@gmail.com', '228094', 'seller_registration', '2024-11-12 00:46:20', 1, '2024-11-11 16:36:20', 2),
(42, 'berosaprince@gmail.com', '485493', 'seller_registration', '2024-11-12 04:52:41', 1, '2024-11-11 20:42:41', 2),
(44, 'berosaprince@gmail.com', '241736', 'password_reset', '2024-11-24 15:42:22', 0, '2024-11-24 07:27:22', 0),
(46, 'icedteru@gmail.com', '117492', 'password_reset', '2024-11-28 18:40:49', 0, '2024-11-28 10:25:49', 0);

-- --------------------------------------------------------

--
-- Table structure for table `product`
--

CREATE TABLE `product` (
  `id` int(11) NOT NULL,
  `shop_name` varchar(100) NOT NULL,
  `brandname` varchar(100) NOT NULL,
  `product_name` varchar(100) NOT NULL,
  `category` varchar(100) NOT NULL,
  `current_price` float NOT NULL,
  `previous_price` float NOT NULL,
  `in_stock` int(11) NOT NULL,
  `product_picture` varchar(500) DEFAULT NULL,
  `description` varchar(255) NOT NULL,
  `full_specs` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`full_specs`)),
  `flash_sale` tinyint(1) NOT NULL DEFAULT 0,
  `date_added` datetime NOT NULL DEFAULT current_timestamp(),
  `sold` int(255) NOT NULL,
  `archive` varchar(10) DEFAULT NULL,
  `archive_date` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `product`
--

INSERT INTO `product` (`id`, `shop_name`, `brandname`, `product_name`, `category`, `current_price`, `previous_price`, `in_stock`, `product_picture`, `description`, `full_specs`, `flash_sale`, `date_added`, `sold`, `archive`, `archive_date`) VALUES
(16, 'WeruTech', 'ASUS', 'ASUS ROG', 'laptop', 1050, 0, 100, '321741166_2987451218229049_731940468379244693_n.jpg', 'GOOD SHIT', '{\"asd123\": \"asd123\", \"BATTERY:\": \" 10000mah\"}', 0, '2024-12-12 13:27:51', 0, NULL, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `seller`
--

CREATE TABLE `seller` (
  `id` int(11) NOT NULL,
  `customer_id` int(11) NOT NULL,
  `shop_name` varchar(255) NOT NULL,
  `shop_address` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`shop_address`)),
  `password_hash` varchar(150) NOT NULL,
  `logo_path` varchar(255) DEFAULT NULL,
  `registration_date` datetime DEFAULT NULL,
  `approval_status` enum('Pending','Approved','Rejected') DEFAULT 'Pending'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `seller`
--

INSERT INTO `seller` (`id`, `customer_id`, `shop_name`, `shop_address`, `password_hash`, `logo_path`, `registration_date`, `approval_status`) VALUES
(6, 8, 'WeruTech', '{\"first_name\": \"weru\", \"last_name\": \"weru\", \"email\": \"icedteru@gmail.com\", \"phone\": \"09456709730\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\"}', 'pbkdf2:sha256:600000$aqXIRWdQ9nz1k8dr$a942de83a374cd0f5dd259fa06cf0d82986f5405653eb2279eabe2cc57c6e8fa', 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wgARCAQ4BDgDASIAAhEB', '2024-11-12 00:38:09', 'Approved'),
(7, 7, 'NiceTech', '{\"first_name\": \"mfer\", \"last_name\": \"teru\", \"email\": \"berosaprince@gmail.com\", \"phone\": \"09564798421\", \"province\": \"Laguna\", \"city\": \"Santa Cruz\", \"postcode\": \"4009\", \"barangay\": \"Santo Angel Norte\", \"street\": \"Aquino\"}', 'pbkdf2:sha256:600000$yyqdnue7eVfkCRXV$f635b7fa22d44630e8947e4346c6cf4cb744686d1d9061ef3b98fb86fa68ab48', 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAASABIAAD/4gI0SUNDX1BST0ZJTEUAAQEAAAIkYXBwbAQAAABtbnRyUkdCIFhZWiAH4QAHAAcADQAWACBhY3NwQVBQTAAAAABBUFBMAAAAAAAAAAAAAAAAAAAAAAAA9tYAAQAAAADTLWFwcGzKGpWCJX8QTTiZE9XR6hWCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAApkZXNj', '2024-11-12 04:44:32', 'Approved');

-- --------------------------------------------------------

--
-- Table structure for table `visitor_logs`
--

CREATE TABLE `visitor_logs` (
  `id` int(11) NOT NULL,
  `visitor_ip` varchar(45) DEFAULT NULL,
  `visit_datetime` datetime DEFAULT current_timestamp(),
  `page_visited` varchar(255) DEFAULT NULL,
  `user_agent` varchar(255) DEFAULT NULL,
  `session_id` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `wishlist`
--

CREATE TABLE `wishlist` (
  `id` int(11) NOT NULL,
  `customer_link` int(11) NOT NULL,
  `product_link` int(11) NOT NULL,
  `date_added` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admin`
--
ALTER TABLE `admin`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `archived`
--
ALTER TABLE `archived`
  ADD PRIMARY KEY (`products_id`);

--
-- Indexes for table `cancellation`
--
ALTER TABLE `cancellation`
  ADD PRIMARY KEY (`cancel_id`),
  ADD KEY `order_id` (`order_id`),
  ADD KEY `customer_id` (`customer_id`),
  ADD KEY `product_id` (`product_id`);
--
-- Indexes for table `cart`
--
ALTER TABLE `cart`
  ADD PRIMARY KEY (`id`),
  ADD KEY `customer_link` (`customer_link`),
  ADD KEY `product_link` (`product_link`);

--
-- Indexes for table `comments`
--
ALTER TABLE `comments`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `customer`
--
ALTER TABLE `customer`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `messages`
--
ALTER TABLE `messages`
  ADD PRIMARY KEY (`id`),
  ADD KEY `sender_id` (`sender_id`),
  ADD KEY `receiver_id` (`receiver_id`);

--
-- Indexes for table `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `notifications_ibfk_1` (`order_id`);

--
-- Indexes for table `order`
--
ALTER TABLE `order`
  ADD PRIMARY KEY (`order_id`),
  ADD KEY `customer_link` (`customer_link`),
  ADD KEY `product_link` (`product_link`);

--
-- Indexes for table `otp`
--
ALTER TABLE `otp`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_email_purpose` (`email`,`purpose`);

--
-- Indexes for table `product`
--
ALTER TABLE `product`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `seller`
--
ALTER TABLE `seller`
  ADD PRIMARY KEY (`id`),
  ADD KEY `customer_id` (`customer_id`);

--
-- Indexes for table `visitor_logs`
--
ALTER TABLE `visitor_logs`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `wishlist`
--
ALTER TABLE `wishlist`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_wishlist_item` (`customer_link`,`product_link`),
  ADD KEY `product_link` (`product_link`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admin`
--
ALTER TABLE `admin`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `archived`
--
ALTER TABLE `archived`
  MODIFY `products_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cancellation`
--
ALTER TABLE `cancellation`
  MODIFY `cancel_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cart`
--
ALTER TABLE `cart`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=150;

--
-- AUTO_INCREMENT for table `comments`
--
ALTER TABLE `comments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=52;

--
-- AUTO_INCREMENT for table `customer`
--
ALTER TABLE `customer`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT for table `messages`
--
ALTER TABLE `messages`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT for table `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=83;

--
-- AUTO_INCREMENT for table `order`
--
ALTER TABLE `order`
  MODIFY `order_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=80;

--
-- AUTO_INCREMENT for table `otp`
--
ALTER TABLE `otp`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=47;

--
-- AUTO_INCREMENT for table `product`
--
ALTER TABLE `product`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `seller`
--
ALTER TABLE `seller`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `visitor_logs`
--
ALTER TABLE `visitor_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `wishlist`
--
ALTER TABLE `wishlist`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `cart`
--
ALTER TABLE `cart`
  ADD CONSTRAINT `cart_ibfk_1` FOREIGN KEY (`customer_link`) REFERENCES `customer` (`id`),
  ADD CONSTRAINT `cart_ibfk_2` FOREIGN KEY (`product_link`) REFERENCES `product` (`id`);

--
-- Constraints for table `messages`
--
ALTER TABLE `messages`
  ADD CONSTRAINT `messages_ibfk_1` FOREIGN KEY (`sender_id`) REFERENCES `customer` (`id`),
  ADD CONSTRAINT `messages_ibfk_2` FOREIGN KEY (`receiver_id`) REFERENCES `customer` (`id`);

--
-- Constraints for table `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `order` (`order_id`) ON DELETE CASCADE;

--
-- Constraints for table `order`
--
ALTER TABLE `order`
  ADD CONSTRAINT `order_ibfk_1` FOREIGN KEY (`customer_link`) REFERENCES `customer` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  ADD CONSTRAINT `order_ibfk_2` FOREIGN KEY (`product_link`) REFERENCES `product` (`id`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Constraints for table `seller`
--
ALTER TABLE `seller`
  ADD CONSTRAINT `seller_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customer` (`id`);

--
-- Constraints for table `wishlist`
--
ALTER TABLE `wishlist`
  ADD CONSTRAINT `wishlist_ibfk_1` FOREIGN KEY (`customer_link`) REFERENCES `customer` (`id`),
  ADD CONSTRAINT `wishlist_ibfk_2` FOREIGN KEY (`product_link`) REFERENCES `product` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
