# M Language Reference

This comprehensive reference covers the M language constructs, functions, and patterns commonly found in Power Query connections. Understanding M language is essential for effective analysis and troubleshooting of Power Query implementations.

## Introduction to M Language

M is a functional, case-sensitive language used by Power Query for data transformation and mashup operations. It's designed to be:

- **Functional**: Based on function composition and immutable data
- **Case-sensitive**: `Table` and `table` are different identifiers
- **Dynamically typed**: Types are determined at runtime
- **Lazy evaluation**: Expressions are evaluated only when needed

## Basic Syntax

### Comments

```text
// Single-line comment
/* Multi-line
   comment */
```

### Identifiers

```text
// Valid identifiers
MyTable
_private
Column1
#"Spaced Name"

// Invalid identifiers
1stColumn    // Cannot start with number
My-Table     // Hyphens not allowed (use #"My-Table")
```

### Literals

#### Text Literals
```text
"Simple text"
"Text with ""quotes"""
"Multi-line
text"
```

#### Number Literals
```text
42          // Integer
3.14        // Decimal
1.23e-4     // Scientific notation
0xFF        // Hexadecimal
```

#### Logical Literals
```text
true
false
```

#### Null Literal
```text
null
```

### Let Expressions

The fundamental structure of M queries:

```text
let
    // Variable definitions
    Source = Excel.CurrentWorkbook(),
    Table1 = Source{[Name="Sheet1"]}[Content],
    Result = Table.TransformColumnTypes(Table1, {{"Column1", type text}})
in
    Result
```

## Data Types

### Primitive Types

| Type | Description | Example |
|------|-------------|---------|
| `type text` | Text strings | `"Hello World"` |
| `type number` | Numeric values | `42`, `3.14` |
| `type logical` | Boolean values | `true`, `false` |
| `type null` | Null value | `null` |
| `type date` | Date values | `#date(2025, 1, 15)` |
| `type time` | Time values | `#time(14, 30, 0)` |
| `type datetime` | Date and time | `#datetime(2025, 1, 15, 14, 30, 0)` |
| `type datetimezone` | Date, time, and timezone | `#datetimezone(2025, 1, 15, 14, 30, 0, -3, 0)` |
| `type duration` | Time duration | `#duration(1, 2, 3, 4)` |
| `type binary` | Binary data | `#binary("SGVsbG8=")` |

### Structured Types

#### Lists
```text
// List creation
{1, 2, 3, 4, 5}
{"Apple", "Banana", "Cherry"}

// List access
MyList{0}        // First item (zero-indexed)
MyList{-1}       // Last item
```

#### Records
```text
// Record creation
[Name = "John", Age = 30, Department = "IT"]

// Record access
MyRecord[Name]
MyRecord[Age]
```

#### Tables
```text
// Table creation
#table(
    {"Name", "Age", "Department"},
    {
        {"John", 30, "IT"},
        {"Jane", 25, "HR"}
    }
)
```

#### Functions
```text
// Function definition
(x, y) => x + y

// Named function
let
    AddNumbers = (x as number, y as number) as number => x + y
in
    AddNumbers
```

## Common M Functions

### Table Functions

#### Table.TransformColumnTypes
Transform column data types:

```text
Table.TransformColumnTypes(
    Source,
    {
        {"Column1", type text},
        {"Column2", Int64.Type},
        {"Column3", type date}
    }
)
```

#### Table.SelectRows
Filter table rows:

```text
// Filter by condition
Table.SelectRows(Source, each [Age] > 25)

// Filter by multiple conditions
Table.SelectRows(Source, each [Age] > 25 and [Department] = "IT")
```

#### Table.SelectColumns
Select specific columns:

```text
Table.SelectColumns(Source, {"Name", "Age"})
```

#### Table.RenameColumns
Rename table columns:

```text
Table.RenameColumns(
    Source,
    {
        {"OldName", "NewName"},
        {"Column1", "FirstColumn"}
    }
)
```

#### Table.AddColumn
Add calculated columns:

```text
Table.AddColumn(
    Source,
    "FullName",
    each [FirstName] & " " & [LastName]
)
```

#### Table.Group
Group and aggregate data:

```text
Table.Group(
    Source,
    {"Department"},
    {
        {"Count", Table.RowCount},
        {"AvgAge", each List.Average([Age]), type number}
    }
)
```

#### Table.Join
Join tables:

```text
Table.Join(
    Table1, {"ID"},
    Table2, {"ID"},
    JoinKind.Inner
)
```

#### Table.Combine
Combine multiple tables:

```text
Table.Combine({Table1, Table2, Table3})
```

### List Functions

#### List.Transform
Transform list items:

```text
List.Transform({1, 2, 3}, each _ * 2)  // {2, 4, 6}
```

#### List.Select
Filter list items:

```text
List.Select({1, 2, 3, 4, 5}, each _ > 3)  // {4, 5}
```

#### List.Generate
Generate lists:

```text
List.Generate(
    () => 1,           // Initial value
    each _ <= 10,      // Condition
    each _ + 1         // Next value
)  // {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}
```

#### List.Accumulate
Accumulate values:

```text
List.Accumulate({1, 2, 3, 4}, 0, (state, current) => state + current)  // 10
```

### Text Functions

#### Text.Combine
Combine text values:

```text
Text.Combine({"Hello", "World"}, " ")  // "Hello World"
```

#### Text.Split
Split text:

```text
Text.Split("Apple,Banana,Cherry", ",")  // {"Apple", "Banana", "Cherry"}
```

#### Text.Replace
Replace text:

```text
Text.Replace("Hello World", "World", "Universe")  // "Hello Universe"
```

#### Text.Length
Get text length:

```text
Text.Length("Hello")  // 5
```

### Date and Time Functions

#### Date.From
Convert to date:

```text
Date.From("2025-01-15")
Date.From(#datetime(2025, 1, 15, 10, 30, 0))
```

#### Date.AddDays
Add days to date:

```text
Date.AddDays(#date(2025, 1, 15), 7)  // 2025-01-22
```

#### DateTime.LocalNow
Get current local date and time:

```text
DateTime.LocalNow()
```

### Logical Functions

#### if-then-else
Conditional logic:

```text
if [Age] >= 18 then "Adult" else "Minor"
```

#### try-otherwise
Error handling:

```text
try [Column1] otherwise null
try Number.From([TextColumn]) otherwise 0
```

### Type Functions

#### Value.Type
Get value type:

```text
Value.Type("Hello")     // type text
Value.Type(42)          // type number
```

#### Value.Is
Check value type:

```text
Value.Is("Hello", type text)    // true
Value.Is(42, type text)         // false
```

## Data Source Functions

### Excel Functions

#### Excel.CurrentWorkbook
Access current workbook:

```text
let
    Source = Excel.CurrentWorkbook(),
    Table1 = Source{[Name="Sheet1"]}[Content]
in
    Table1
```

#### Excel.Workbook
Access external workbook:

```text
Excel.Workbook(File.Contents("C:\Data\External.xlsx"))
```

### File Functions

#### File.Contents
Read file contents:

```text
File.Contents("C:\Data\file.txt")
```

#### Folder.Contents
List folder contents:

```text
Folder.Contents("C:\Data\")
```

### Web Functions

#### Web.Contents
Access web content:

```text
Web.Contents("https://api.example.com/data")
```

#### Web.Page
Parse web page:

```text
Web.Page(Web.Contents("https://example.com"))
```

### Database Functions

#### Sql.Database
Connect to SQL Server:

```text
Sql.Database("server", "database")
```

#### Sql.Databases
List databases:

```text
Sql.Databases("server")
```

## Advanced Patterns

### Custom Functions

```text
let
    // Define custom function
    CalculateAge = (birthDate as date) as number =>
        let
            today = Date.From(DateTime.LocalNow()),
            age = Date.Year(today) - Date.Year(birthDate)
        in
            age,
    
    // Use custom function
    Source = Excel.CurrentWorkbook(){[Name="People"]}[Content],
    AddAge = Table.AddColumn(Source, "Age", each CalculateAge([BirthDate]))
in
    AddAge
```

### Error Handling

```text
let
    Source = Excel.CurrentWorkbook(),
    SafeTable = try Source{[Name="MayNotExist"]}[Content] otherwise #table({"Column1"}, {}),
    CleanData = Table.TransformColumns(
        SafeTable,
        {
            {"NumericColumn", each try Number.From(_) otherwise null}
        }
    )
in
    CleanData
```

### Dynamic Column Selection

```text
let
    Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
    ColumnNames = Table.ColumnNames(Source),
    NumericColumns = List.Select(
        ColumnNames, 
        each Value.Is(Table.Column(Source, _){0}?, type number)
    ),
    SelectNumeric = Table.SelectColumns(Source, NumericColumns)
in
    SelectNumeric
```

### Recursive Functions

```text
let
    // Fibonacci sequence
    Fibonacci = (n as number) as number =>
        if n <= 1 then n
        else @Fibonacci(n - 1) + @Fibonacci(n - 2),
    
    Result = Fibonacci(10)
in
    Result
```

## Common Patterns and Idioms

### Unpivot Pattern

```text
let
    Source = Excel.CurrentWorkbook(){[Name="WideData"]}[Content],
    UnpivotColumns = Table.UnpivotOtherColumns(
        Source, 
        {"ID", "Name"}, 
        "Attribute", 
        "Value"
    )
in
    UnpivotColumns
```

### Pivot Pattern

```text
let
    Source = Excel.CurrentWorkbook(){[Name="LongData"]}[Content],
    PivotTable = Table.Pivot(
        Source,
        List.Distinct(Source[Category]),
        "Category",
        "Value",
        List.Sum
    )
in
    PivotTable
```

### Merge Pattern

```text
let
    Table1 = Excel.CurrentWorkbook(){[Name="Orders"]}[Content],
    Table2 = Excel.CurrentWorkbook(){[Name="Customers"]}[Content],
    MergedTable = Table.NestedJoin(
        Table1, {"CustomerID"},
        Table2, {"ID"},
        "CustomerInfo",
        JoinKind.LeftOuter
    ),
    ExpandedTable = Table.ExpandTableColumn(
        MergedTable,
        "CustomerInfo",
        {"Name", "Email"},
        {"CustomerName", "CustomerEmail"}
    )
in
    ExpandedTable
```

### Append Pattern

```text
let
    Table1 = Excel.CurrentWorkbook(){[Name="Q1Data"]}[Content],
    Table2 = Excel.CurrentWorkbook(){[Name="Q2Data"]}[Content],
    Table3 = Excel.CurrentWorkbook(){[Name="Q3Data"]}[Content],
    Table4 = Excel.CurrentWorkbook(){[Name="Q4Data"]}[Content],
    CombinedTable = Table.Combine({Table1, Table2, Table3, Table4})
in
    CombinedTable
```

## Performance Optimization

### Query Folding

Query folding allows operations to be pushed down to the data source:

```text
// Good - Operations can be folded
let
    Source = Sql.Database("server", "database"),
    Table1 = Source{[Schema="dbo",Item="Orders"]}[Data],
    FilteredRows = Table.SelectRows(Table1, each [OrderDate] >= #date(2025, 1, 1)),
    SelectedColumns = Table.SelectColumns(FilteredRows, {"OrderID", "CustomerID", "OrderDate"})
in
    SelectedColumns

// Avoid - Custom functions break query folding
let
    Source = Sql.Database("server", "database"),
    Table1 = Source{[Schema="dbo",Item="Orders"]}[Data],
    AddCustomColumn = Table.AddColumn(Table1, "Custom", each "Value"),  // Breaks folding
    FilteredRows = Table.SelectRows(AddCustomColumn, each [OrderDate] >= #date(2025, 1, 1))
in
    FilteredRows
```

### Efficient Filtering

```text
// Efficient - Filter early
let
    Source = Excel.CurrentWorkbook(){[Name="LargeData"]}[Content],
    FilteredFirst = Table.SelectRows(Source, each [Status] = "Active"),
    TransformedData = Table.TransformColumnTypes(FilteredFirst, {{"Amount", Currency.Type}})
in
    TransformedData

// Inefficient - Filter late
let
    Source = Excel.CurrentWorkbook(){[Name="LargeData"]}[Content],
    TransformedData = Table.TransformColumnTypes(Source, {{"Amount", Currency.Type}}),
    FilteredLast = Table.SelectRows(TransformedData, each [Status] = "Active")
in
    FilteredLast
```

## Security Considerations

### Credential Management

```text
// Avoid hardcoded credentials
let
    // Bad
    Source = Sql.Database("server", "database", [Username="user", Password="password123"])
in
    Source

// Better - Use Windows authentication or stored credentials
let
    Source = Sql.Database("server", "database")  // Uses Windows auth
in
    Source
```

### Path Security

```text
// Avoid hardcoded paths
let
    // Bad
    Source = Excel.Workbook(File.Contents("C:\Users\John\Documents\data.xlsx"))
in
    Source

// Better - Use relative paths or parameters
let
    Source = Excel.CurrentWorkbook()  // Current workbook
in
    Source
```

## Debugging and Troubleshooting

### Common Error Messages

#### "Expression.Error: The column 'ColumnName' of the table wasn't found"
- **Cause**: Referenced column doesn't exist
- **Solution**: Check column names, use `Table.ColumnNames()` to list available columns

#### "Expression.Error: We cannot convert the value to type Text"
- **Cause**: Type conversion failed
- **Solution**: Use `try...otherwise` or check data types first

#### "DataSource.Error: We couldn't authenticate with the credentials provided"
- **Cause**: Authentication failure
- **Solution**: Check credentials, connection strings, and permissions

### Debugging Techniques

#### Step-by-Step Evaluation
```text
let
    Step1 = Excel.CurrentWorkbook(),
    Step2 = Step1{[Name="Data"]}[Content],
    Step3 = Table.SelectRows(Step2, each [Amount] > 0),
    Step4 = Table.TransformColumnTypes(Step3, {{"Amount", Currency.Type}})
in
    Step4  // Change to Step1, Step2, or Step3 to debug intermediate steps
```

#### Type Inspection
```text
let
    Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
    ColumnTypes = List.Transform(
        Table.ColumnNames(Source),
        each [Column = _, Type = Value.Type(Table.Column(Source, _){0}?)]
    )
in
    ColumnTypes
```

## Best Practices

### Naming Conventions

```text
let
    // Use descriptive names
    SourceData = Excel.CurrentWorkbook(){[Name="RawData"]}[Content],
    FilteredActiveRecords = Table.SelectRows(SourceData, each [Status] = "Active"),
    CleanedData = Table.TransformColumnTypes(
        FilteredActiveRecords,
        {{"Amount", Currency.Type}, {"Date", type date}}
    ),
    FinalResult = Table.SelectColumns(CleanedData, {"ID", "Name", "Amount", "Date"})
in
    FinalResult
```

### Documentation

```text
let
    // Step 1: Load source data from current workbook
    SourceData = Excel.CurrentWorkbook(){[Name="SalesData"]}[Content],
    
    // Step 2: Filter for current year only
    CurrentYearData = Table.SelectRows(
        SourceData, 
        each Date.Year([SaleDate]) = Date.Year(DateTime.LocalNow())
    ),
    
    // Step 3: Calculate derived metrics
    EnrichedData = Table.AddColumn(
        CurrentYearData,
        "Revenue",
        each [Quantity] * [UnitPrice],
        Currency.Type
    )
in
    EnrichedData
```

### Error Prevention

```text
let
    Source = Excel.CurrentWorkbook(),
    
    // Safe table access with fallback
    SafeTableAccess = (tableName as text) as table =>
        let
            AllTables = Source,
            TableExists = List.Contains(Table.Column(AllTables, "Name"), tableName),
            Result = if TableExists 
                     then AllTables{[Name=tableName]}[Content]
                     else #table({}, {})
        in
            Result,
    
    Data = SafeTableAccess("MayNotExist")
in
    Data
```

## Version Compatibility

### Power Query Versions

Different versions of Power Query support different M language features:

| Feature | Excel 2016 | Excel 2019 | Excel 365 |
|---------|------------|------------|-----------|
| Basic M functions | ✅ | ✅ | ✅ |
| Advanced connectors | ⚠️ | ✅ | ✅ |
| Custom functions | ✅ | ✅ | ✅ |
| Query folding | ✅ | ✅ | ✅ |
| Dataflows | ❌ | ⚠️ | ✅ |

### Compatibility Patterns

```text
// Version-safe date handling
let
    SafeDateFrom = (value) =>
        try Date.From(value)
        otherwise try Date.FromText(Text.From(value))
        otherwise null,
    
    Source = Excel.CurrentWorkbook(){[Name="Data"]}[Content],
    ConvertDates = Table.TransformColumns(
        Source,
        {{"DateColumn", SafeDateFrom}}
    )
in
    ConvertDates
```

## Resources and References

### Official Documentation
- [Microsoft Power Query M Language Reference](https://docs.microsoft.com/en-us/powerquery-m/)
- [Power Query M Function Reference](https://docs.microsoft.com/en-us/powerquery-m/power-query-m-function-reference)

### Community Resources
- [Power Query Community](https://community.powerbi.com/t5/Power-Query/bd-p/power-bi-services)
- [Excel Power Query Forum](https://techcommunity.microsoft.com/t5/excel/ct-p/Excel_Cat)

### Learning Materials
- [Power Query Formula Language Specification](https://www.microsoft.com/en-us/download/details.aspx?id=320)
- [M Language Quick Reference](https://docs.microsoft.com/en-us/powerquery-m/quick-tour-of-the-power-query-m-formula-language)

---

This M Language Reference provides comprehensive coverage of the language constructs and patterns you'll encounter when analyzing Power Query connections with Excel Power Query Extractor. Use this reference to better understand the M code extracted from your Excel files and to troubleshoot complex queries.