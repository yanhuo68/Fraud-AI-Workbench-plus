erDiagram
    creditcard_csv {
          Time float64
          V1 float64
          V2 float64
          V3 float64
          V4 float64
          V5 float64
          V6 float64
          V7 float64
          V8 float64
          V9 float64
          V10 float64
          V11 float64
          V12 float64
          V13 float64
          V14 float64
          V15 float64
          V16 float64
          V17 float64
          V18 float64
          V19 float64
          V20 float64
          V21 float64
          V22 float64
          V23 float64
          V24 float64
          V25 float64
          V26 float64
          V27 float64
          V28 float64
          Amount float64
          Class int64
    }
    fraud_detection_dataset_csv {
        * Transaction_ID object
          User_ID int64
          Transaction_Amount float64
          Transaction_Type object
          Time_of_Transaction float64
          Device_Used object
          Location object
          Previous_Fraudulent_Transactions int64
          Account_Age int64
          Number_of_Transactions_Last_24H int64
          Payment_Method object
          Fraudulent int64
    }
    Customers {
        * CustomerID int64
          FirstName object
          LastName object
          Email object
          CreatedAt object
    }
    Categories {
        * CategoryID int64
          CategoryName object
    }
    Products {
        * ProductID int64
          ProductName object
          Price int64
          CategoryID int64
    }
    Orders {
        * OrderID int64
          OrderDate object
          CustomerID int64
          TotalAmount float64
    }
    OrderDetails {
        * OrderDetailID int64
          OrderID int64
          ProductID int64
          Quantity int64
          UnitPrice float64
    }
    test_transactions_csv {
        * transaction_id object
          amount float64
          is_fraud int64
    }
    test_chunked_csv {
        * a int64
          b int64
    }
    creditcard_fraud_data_csv {
          Time int64
          V1 float64
          V2 float64
          V3 float64
          V4 float64
          V5 float64
          V6 float64
          V7 float64
          V8 float64
          V9 float64
          V10 float64
          V11 float64
          V12 float64
          V13 float64
          V14 float64
          V15 float64
          V16 float64
          V17 float64
          V18 float64
          V19 float64
          V20 float64
          V21 float64
          V22 float64
          V23 float64
          V24 float64
          V25 float64
          V26 float64
          V27 float64
          V28 float64
          Amount float64
          Class int64
    }
    creditcard_short_1_csv {
          Time int64
          V1 float64
          V2 float64
          V3 float64
          V4 float64
          V5 float64
          V6 float64
          V7 float64
          V8 float64
          V9 float64
          V10 float64
          V11 float64
          V12 float64
          V13 float64
          V14 float64
          V15 float64
          V16 float64
          V17 float64
          V18 float64
          V19 float64
          V20 float64
          V21 float64
          V22 float64
          V23 float64
          V24 float64
          V25 float64
          V26 float64
          V27 float64
          V28 float64
          Amount float64
          Class int64
    }
    creditcard_csv }o--|| test_chunked_csv : "Class → a"
    fraud_detection_dataset_csv }o--|| Customers : "Previous_Fraudulent_Transactions → CustomerID"
    fraud_detection_dataset_csv }o--|| Customers : "Account_Age → CustomerID"
    fraud_detection_dataset_csv }o--|| Customers : "Number_of_Transactions_Last_24H → CustomerID"
    fraud_detection_dataset_csv }o--|| Categories : "Previous_Fraudulent_Transactions → CategoryID"
    fraud_detection_dataset_csv }o--|| Categories : "Number_of_Transactions_Last_24H → CategoryID"
    fraud_detection_dataset_csv }o--|| Products : "Previous_Fraudulent_Transactions → ProductID"
    fraud_detection_dataset_csv }o--|| Products : "Number_of_Transactions_Last_24H → ProductID"
    fraud_detection_dataset_csv }o--|| Orders : "Previous_Fraudulent_Transactions → OrderID"
    fraud_detection_dataset_csv }o--|| Orders : "Account_Age → OrderID"
    fraud_detection_dataset_csv }o--|| Orders : "Number_of_Transactions_Last_24H → OrderID"
    fraud_detection_dataset_csv }o--|| OrderDetails : "Previous_Fraudulent_Transactions → OrderDetailID"
    fraud_detection_dataset_csv }o--|| OrderDetails : "Account_Age → OrderDetailID"
    fraud_detection_dataset_csv }o--|| OrderDetails : "Number_of_Transactions_Last_24H → OrderDetailID"
    fraud_detection_dataset_csv }o--|| test_chunked_csv : "Previous_Fraudulent_Transactions → a"
    fraud_detection_dataset_csv }o--|| test_chunked_csv : "Account_Age → a"
    fraud_detection_dataset_csv }o--|| test_chunked_csv : "Number_of_Transactions_Last_24H → a"
    fraud_detection_dataset_csv }o--|| test_chunked_csv : "Fraudulent → a"
    Customers }o--|| Categories : "CustomerID → CategoryID"
    Customers }o--|| Products : "CustomerID → ProductID"
    Customers }o--|| Orders : "CustomerID → OrderID"
    Customers }o--|| OrderDetails : "CustomerID → OrderDetailID"
    Customers }o--|| test_chunked_csv : "CustomerID → a"
    Categories }o--|| Customers : "CategoryID → CustomerID"
    Categories }o--|| Products : "CategoryID → ProductID"
    Categories }o--|| Orders : "CategoryID → OrderID"
    Categories }o--|| OrderDetails : "CategoryID → OrderDetailID"
    Categories }o--|| test_chunked_csv : "CategoryID → a"
    Products }o--|| Customers : "ProductID → CustomerID"
    Products }o--|| Customers : "CategoryID → CustomerID"
    Products }o--|| Categories : "ProductID → CategoryID"
    Products }o--|| Categories : "CategoryID → CategoryID"
    Products }o--|| Orders : "ProductID → OrderID"
    Products }o--|| Orders : "Price → OrderID"
    Products }o--|| Orders : "CategoryID → OrderID"
    Products }o--|| OrderDetails : "ProductID → OrderDetailID"
    Products }o--|| OrderDetails : "Price → OrderDetailID"
    Products }o--|| OrderDetails : "CategoryID → OrderDetailID"
    Products }o--|| test_chunked_csv : "ProductID → a"
    Products }o--|| test_chunked_csv : "Price → a"
    Products }o--|| test_chunked_csv : "CategoryID → a"
    Orders }o--|| Customers : "OrderID → CustomerID"
    Orders }o--|| Customers : "CustomerID → CustomerID"
    Orders }o--|| Categories : "CustomerID → CategoryID"
    Orders }o--|| Products : "CustomerID → ProductID"
    Orders }o--|| OrderDetails : "OrderID → OrderDetailID"
    Orders }o--|| OrderDetails : "CustomerID → OrderDetailID"
    Orders }o--|| test_chunked_csv : "OrderID → a"
    Orders }o--|| test_chunked_csv : "CustomerID → a"
    OrderDetails }o--|| Customers : "OrderDetailID → CustomerID"
    OrderDetails }o--|| Customers : "OrderID → CustomerID"
    OrderDetails }o--|| Customers : "ProductID → CustomerID"
    OrderDetails }o--|| Customers : "Quantity → CustomerID"
    OrderDetails }o--|| Categories : "ProductID → CategoryID"
    OrderDetails }o--|| Categories : "Quantity → CategoryID"
    OrderDetails }o--|| Products : "ProductID → ProductID"
    OrderDetails }o--|| Products : "Quantity → ProductID"
    OrderDetails }o--|| Orders : "OrderDetailID → OrderID"
    OrderDetails }o--|| Orders : "OrderID → OrderID"
    OrderDetails }o--|| Orders : "ProductID → OrderID"
    OrderDetails }o--|| Orders : "Quantity → OrderID"
    OrderDetails }o--|| test_chunked_csv : "OrderDetailID → a"
    OrderDetails }o--|| test_chunked_csv : "OrderID → a"
    OrderDetails }o--|| test_chunked_csv : "ProductID → a"
    OrderDetails }o--|| test_chunked_csv : "Quantity → a"
    test_transactions_csv }o--|| Customers : "is_fraud → CustomerID"
    test_transactions_csv }o--|| Categories : "is_fraud → CategoryID"
    test_transactions_csv }o--|| Products : "is_fraud → ProductID"
    test_transactions_csv }o--|| Orders : "is_fraud → OrderID"
    test_transactions_csv }o--|| OrderDetails : "is_fraud → OrderDetailID"
    test_transactions_csv }o--|| test_chunked_csv : "is_fraud → a"
    test_chunked_csv }o--|| Customers : "a → CustomerID"
    test_chunked_csv }o--|| Customers : "b → CustomerID"
    test_chunked_csv }o--|| Orders : "a → OrderID"
    test_chunked_csv }o--|| Orders : "b → OrderID"
    test_chunked_csv }o--|| OrderDetails : "a → OrderDetailID"
    test_chunked_csv }o--|| OrderDetails : "b → OrderDetailID"
    creditcard_fraud_data_csv }o--|| test_chunked_csv : "Time → a"
    creditcard_fraud_data_csv }o--|| test_chunked_csv : "Class → a"
    creditcard_short_1_csv }o--|| test_chunked_csv : "Time → a"
    creditcard_short_1_csv }o--|| test_chunked_csv : "Class → a"