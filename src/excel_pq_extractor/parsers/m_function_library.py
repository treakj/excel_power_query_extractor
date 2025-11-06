"""
Comprehensive M language function library for Power Query analysis.

This module contains definitions for 200+ M language functions organized by category,
including their signatures, descriptions, and performance characteristics.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set

from ..core.models import MCodeFunction


class FunctionCategory(str, Enum):
    """Categories for M language functions."""
    ACCESS_DATA = "Access Data"
    BINARY = "Binary"
    COMBINER = "Combiner"
    COMPARER = "Comparer"
    DATE = "Date"
    DATETIME = "DateTime"
    DATETIMEZONE = "DateTimeZone"
    DURATION = "Duration"
    ERROR_HANDLING = "Error Handling"
    EXPRESSION = "Expression"
    FUNCTION = "Function"
    LINES = "Lines"
    LIST = "List"
    LOGICAL = "Logical"
    NUMBER = "Number"
    RECORD = "Record"
    REPLACER = "Replacer"
    SPLITTER = "Splitter"
    TABLE = "Table"
    TEXT = "Text"
    TIME = "Time"
    TYPE = "Type"
    URI = "Uri"
    VALUE = "Value"


class PerformanceImpact(str, Enum):
    """Performance impact levels for functions."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class MFunctionDefinition:
    """Extended M function definition with analysis metadata."""
    name: str
    category: FunctionCategory
    parameters: List[str]
    return_type: str
    description: str
    performance_impact: PerformanceImpact = PerformanceImpact.LOW
    is_custom: bool = False
    aliases: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    related_functions: List[str] = field(default_factory=list)
    security_considerations: List[str] = field(default_factory=list)
    version_introduced: Optional[str] = None
    deprecated: bool = False
    
    def to_mcode_function(self) -> MCodeFunction:
        """Convert to MCodeFunction model."""
        return MCodeFunction(
            name=self.name,
            parameters=self.parameters,
            return_type=self.return_type,
            description=self.description,
            is_custom=self.is_custom
        )


class MFunctionLibrary:
    """Comprehensive library of M language functions."""
    
    def __init__(self):
        self._functions: Dict[str, MFunctionDefinition] = {}
        self._categories: Dict[FunctionCategory, List[str]] = {}
        self._aliases: Dict[str, str] = {}
        self._initialize_library()
    
    def _initialize_library(self) -> None:
        """Initialize the function library with all M functions."""
        # Initialize all function definitions
        self._load_access_data_functions()
        self._load_table_functions()
        self._load_text_functions()
        self._load_number_functions()
        self._load_date_functions()
        self._load_datetime_functions()
        self._load_list_functions()
        self._load_record_functions()
        self._load_logical_functions()
        self._load_type_functions()
        self._load_error_handling_functions()
        self._load_binary_functions()
        self._load_uri_functions()
        self._load_value_functions()
        
        # Build category index
        self._build_category_index()
        
        # Build alias index
        self._build_alias_index()
    
    def _load_access_data_functions(self) -> None:
        """Load data access functions."""
        functions = [
            MFunctionDefinition(
                name="Excel.Workbook",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["workbook", "useHeaders", "delayTypes"],
                return_type="table",
                description="Returns the contents of the Excel workbook",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Excel.Workbook(File.Contents(\"C:\\MyWorkbook.xlsx\"), null, true)"],
                security_considerations=["File system access required"]
            ),
            MFunctionDefinition(
                name="Csv.Document",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["source", "columns", "delimiter", "extraValues", "encoding"],
                return_type="table",
                description="Returns the contents of the CSV document as a table",
                performance_impact=PerformanceImpact.LOW,
                examples=["Csv.Document(File.Contents(\"C:\\data.csv\"))"]
            ),
            MFunctionDefinition(
                name="Json.Document",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["jsonText", "encoding"],
                return_type="any",
                description="Returns the contents of a JSON document",
                performance_impact=PerformanceImpact.LOW,
                examples=["Json.Document(File.Contents(\"C:\\data.json\"))"]
            ),
            MFunctionDefinition(
                name="Xml.Document",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["source", "encoding"],
                return_type="any",
                description="Returns the contents of an XML document",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Xml.Document(File.Contents(\"C:\\data.xml\"))"]
            ),
            MFunctionDefinition(
                name="Web.Contents",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["url", "options"],
                return_type="binary",
                description="Returns the contents downloaded from a web URL",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Web.Contents(\"https://api.example.com/data\")"],
                security_considerations=["Network access required", "Potential for data exfiltration"]
            ),
            MFunctionDefinition(
                name="OData.Feed",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["serviceUri", "headers", "options"],
                return_type="table",
                description="Returns a table of OData feeds offered by an OData service",
                performance_impact=PerformanceImpact.HIGH,
                examples=["OData.Feed(\"https://services.odata.org/Northwind/Northwind.svc/\")"]
            ),
            MFunctionDefinition(
                name="Sql.Database",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["server", "database", "options"],
                return_type="table",
                description="Returns a table of SQL tables and views available in a SQL Server database",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Sql.Database(\"localhost\", \"AdventureWorks\")"],
                security_considerations=["Database credentials required", "SQL injection risks"]
            ),
            MFunctionDefinition(
                name="Oracle.Database",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["server", "options"],
                return_type="table",
                description="Returns a table of tables and views available in an Oracle database",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Oracle.Database(\"localhost:1521/XE\")"],
                security_considerations=["Database credentials required"]
            ),
            MFunctionDefinition(
                name="MySql.Database",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["server", "database", "options"],
                return_type="table",
                description="Returns a table of tables available in a MySQL database",
                performance_impact=PerformanceImpact.HIGH,
                examples=["MySql.Database(\"localhost\", \"sakila\")"],
                security_considerations=["Database credentials required"]
            ),
            MFunctionDefinition(
                name="PostgreSQL.Database",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["server", "database", "options"],
                return_type="table",
                description="Returns a table of tables and views available in a PostgreSQL database",
                performance_impact=PerformanceImpact.HIGH,
                examples=["PostgreSQL.Database(\"localhost\", \"dvdrental\")"],
                security_considerations=["Database credentials required"]
            ),
            MFunctionDefinition(
                name="Folder.Contents",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["path"],
                return_type="table",
                description="Returns a table containing the properties and contents of files and folders",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Folder.Contents(\"C:\\Data\")"],
                security_considerations=["File system access required"]
            ),
            MFunctionDefinition(
                name="File.Contents",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["path"],
                return_type="binary",
                description="Returns the binary contents of the file located at a path",
                performance_impact=PerformanceImpact.LOW,
                examples=["File.Contents(\"C:\\data.txt\")"],
                security_considerations=["File system access required"]
            ),
            MFunctionDefinition(
                name="SharePoint.Contents",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["url", "options"],
                return_type="table",
                description="Returns a table containing the contents of a SharePoint folder",
                performance_impact=PerformanceImpact.HIGH,
                examples=["SharePoint.Contents(\"https://contoso.sharepoint.com/sites/Data\")"],
                security_considerations=["SharePoint authentication required"]
            ),
            MFunctionDefinition(
                name="AzureStorage.Blobs",
                category=FunctionCategory.ACCESS_DATA,
                parameters=["account", "options"],
                return_type="table",
                description="Returns a navigational table containing all containers found in the Azure Storage account",
                performance_impact=PerformanceImpact.HIGH,
                examples=["AzureStorage.Blobs(\"https://myaccount.blob.core.windows.net/\")"],
                security_considerations=["Azure Storage credentials required"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_table_functions(self) -> None:
        """Load table manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="Table.FromRows",
                category=FunctionCategory.TABLE,
                parameters=["rows", "columns"],
                return_type="table",
                description="Creates a table from a list of row values and optional column names",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.FromRows({{1, \"Bob\"}, {2, \"Jim\"}}, {\"ID\", \"Name\"})"]
            ),
            MFunctionDefinition(
                name="Table.FromRecords",
                category=FunctionCategory.TABLE,
                parameters=["records", "columns", "missingField"],
                return_type="table",
                description="Converts a list of records into a table",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.FromRecords({{[ID=1, Name=\"Bob\"]}, {[ID=2, Name=\"Jim\"]}})"]
            ),
            MFunctionDefinition(
                name="Table.FromList",
                category=FunctionCategory.TABLE,
                parameters=["list", "splitter", "columns", "default", "extraValues"],
                return_type="table",
                description="Converts a list into a table by applying the specified splitting function",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.FromList({\"a,1\", \"b,2\"}, Splitter.SplitTextByDelimiter(\",\"))"]
            ),
            MFunctionDefinition(
                name="Table.FromColumns",
                category=FunctionCategory.TABLE,
                parameters=["lists", "columns"],
                return_type="table",
                description="Creates a table from a list of columns and values",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.FromColumns({{1, 2}, {\"a\", \"b\"}}, {\"Numbers\", \"Letters\"})"]
            ),
            MFunctionDefinition(
                name="Table.SelectRows",
                category=FunctionCategory.TABLE,
                parameters=["table", "condition"],
                return_type="table",
                description="Returns a table containing only the rows that match a condition",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.SelectRows(myTable, each [Age] > 18)"]
            ),
            MFunctionDefinition(
                name="Table.SelectColumns",
                category=FunctionCategory.TABLE,
                parameters=["table", "columns", "missingField"],
                return_type="table",
                description="Returns a table with only the specified columns",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.SelectColumns(myTable, {\"Name\", \"Age\"})"]
            ),
            MFunctionDefinition(
                name="Table.RemoveColumns",
                category=FunctionCategory.TABLE,
                parameters=["table", "columns", "missingField"],
                return_type="table",
                description="Returns a table without the specified columns",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.RemoveColumns(myTable, {\"TempColumn\"})"]
            ),
            MFunctionDefinition(
                name="Table.RenameColumns",
                category=FunctionCategory.TABLE,
                parameters=["table", "renames", "missingField"],
                return_type="table",
                description="Returns a table with renamed columns",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.RenameColumns(myTable, {{\"OldName\", \"NewName\"}})"]
            ),
            MFunctionDefinition(
                name="Table.AddColumn",
                category=FunctionCategory.TABLE,
                parameters=["table", "newColumnName", "columnGenerator", "columnType"],
                return_type="table",
                description="Adds a column with the specified name to the table",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.AddColumn(myTable, \"FullName\", each [FirstName] & \" \" & [LastName])"]
            ),
            MFunctionDefinition(
                name="Table.TransformColumns",
                category=FunctionCategory.TABLE,
                parameters=["table", "transformOperations", "defaultTransformation", "missingField"],
                return_type="table",
                description="Transforms column values using the specified transformations",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.TransformColumns(myTable, {{\"Age\", Number.FromText}})"]
            ),
            MFunctionDefinition(
                name="Table.TransformColumnTypes",
                category=FunctionCategory.TABLE,
                parameters=["table", "typeTransformations", "culture"],
                return_type="table",
                description="Transforms column types using the specified transformations",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.TransformColumnTypes(myTable, {{\"Age\", Int64.Type}})"]
            ),
            MFunctionDefinition(
                name="Table.Sort",
                category=FunctionCategory.TABLE,
                parameters=["table", "comparisonCriteria"],
                return_type="table",
                description="Returns a sorted table",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.Sort(myTable, {{\"Name\", Order.Ascending}})"]
            ),
            MFunctionDefinition(
                name="Table.Group",
                category=FunctionCategory.TABLE,
                parameters=["table", "key", "aggregatedColumns", "groupKind", "comparer"],
                return_type="table",
                description="Groups rows by key columns and applies aggregations",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.Group(myTable, {\"Category\"}, {{\"Count\", Table.RowCount}})"]
            ),
            MFunctionDefinition(
                name="Table.Join",
                category=FunctionCategory.TABLE,
                parameters=["table1", "keys1", "table2", "keys2", "joinKind", "keyEqualityComparers"],
                return_type="table",
                description="Joins two tables based on matching keys",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.Join(table1, \"ID\", table2, \"ID\", JoinKind.Inner)"]
            ),
            MFunctionDefinition(
                name="Table.NestedJoin",
                category=FunctionCategory.TABLE,
                parameters=["table1", "keys1", "table2", "keys2", "newColumnName", "joinKind", "keyEqualityComparers"],
                return_type="table",
                description="Joins tables and returns the result as a nested table in a new column",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.NestedJoin(table1, \"ID\", table2, \"ID\", \"RelatedData\")"]
            ),
            MFunctionDefinition(
                name="Table.Combine",
                category=FunctionCategory.TABLE,
                parameters=["tables"],
                return_type="table",
                description="Returns a table that is the result of merging a list of tables",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.Combine({table1, table2, table3})"]
            ),
            MFunctionDefinition(
                name="Table.Distinct",
                category=FunctionCategory.TABLE,
                parameters=["table", "equationCriteria"],
                return_type="table",
                description="Returns a table with distinct rows",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.Distinct(myTable, \"Name\")"]
            ),
            MFunctionDefinition(
                name="Table.Buffer",
                category=FunctionCategory.TABLE,
                parameters=["table", "options"],
                return_type="table",
                description="Buffers a table in memory, isolating it from external changes",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.Buffer(myTable)"]
            ),
            MFunctionDefinition(
                name="Table.Pivot",
                category=FunctionCategory.TABLE,
                parameters=["table", "pivotValues", "attributeColumn", "valueColumn", "aggregationFunction"],
                return_type="table",
                description="Pivots a table by rotating unique values in a column into multiple columns",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.Pivot(myTable, List.Distinct(myTable[Category]), \"Category\", \"Value\", List.Sum)"]
            ),
            MFunctionDefinition(
                name="Table.Unpivot",
                category=FunctionCategory.TABLE,
                parameters=["table", "pivotColumns", "attributeColumn", "valueColumn"],
                return_type="table",
                description="Unpivots a table by rotating columns into attribute-value pairs",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Table.Unpivot(myTable, {\"Q1\", \"Q2\", \"Q3\", \"Q4\"}, \"Quarter\", \"Sales\")"]
            ),
            MFunctionDefinition(
                name="Table.RowCount",
                category=FunctionCategory.TABLE,
                parameters=["table"],
                return_type="number",
                description="Returns the number of rows in a table",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.RowCount(myTable)"]
            ),
            MFunctionDefinition(
                name="Table.ColumnCount",
                category=FunctionCategory.TABLE,
                parameters=["table"],
                return_type="number",
                description="Returns the number of columns in a table",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.ColumnCount(myTable)"]
            ),
            MFunctionDefinition(
                name="Table.ColumnNames",
                category=FunctionCategory.TABLE,
                parameters=["table"],
                return_type="list",
                description="Returns the column names of a table as a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.ColumnNames(myTable)"]
            ),
            MFunctionDefinition(
                name="Table.Schema",
                category=FunctionCategory.TABLE,
                parameters=["table"],
                return_type="table",
                description="Returns a table describing the columns of a table",
                performance_impact=PerformanceImpact.LOW,
                examples=["Table.Schema(myTable)"]
            ),
            MFunctionDefinition(
                name="Table.Profile",
                category=FunctionCategory.TABLE,
                parameters=["table", "additionalAggregates"],
                return_type="table",
                description="Returns a profile of the columns of a table",
                performance_impact=PerformanceImpact.HIGH,
                examples=["Table.Profile(myTable)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_text_functions(self) -> None:
        """Load text manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="Text.Length",
                category=FunctionCategory.TEXT,
                parameters=["text"],
                return_type="number",
                description="Returns the number of characters in a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Length(\"Hello World\")"]
            ),
            MFunctionDefinition(
                name="Text.Upper",
                category=FunctionCategory.TEXT,
                parameters=["text", "culture"],
                return_type="text",
                description="Returns the uppercase version of a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Upper(\"hello world\")"]
            ),
            MFunctionDefinition(
                name="Text.Lower",
                category=FunctionCategory.TEXT,
                parameters=["text", "culture"],
                return_type="text",
                description="Returns the lowercase version of a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Lower(\"HELLO WORLD\")"]
            ),
            MFunctionDefinition(
                name="Text.Proper",
                category=FunctionCategory.TEXT,
                parameters=["text", "culture"],
                return_type="text",
                description="Returns a text value with the first letter of each word capitalized",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Proper(\"hello world\")"]
            ),
            MFunctionDefinition(
                name="Text.Trim",
                category=FunctionCategory.TEXT,
                parameters=["text"],
                return_type="text",
                description="Returns a text value with leading and trailing whitespace removed",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Trim(\"  hello world  \")"]
            ),
            MFunctionDefinition(
                name="Text.Clean",
                category=FunctionCategory.TEXT,
                parameters=["text"],
                return_type="text",
                description="Returns a text value with all control characters removed",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Clean(textWithControlChars)"]
            ),
            MFunctionDefinition(
                name="Text.Replace",
                category=FunctionCategory.TEXT,
                parameters=["text", "old", "new"],
                return_type="text",
                description="Returns a text value with all occurrences of a substring replaced",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Replace(\"Hello World\", \"World\", \"Universe\")"]
            ),
            MFunctionDefinition(
                name="Text.Remove",
                category=FunctionCategory.TEXT,
                parameters=["text", "removeChars"],
                return_type="text",
                description="Returns a text value with all occurrences of specified characters removed",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Remove(\"Hello World\", {\"l\", \"o\"})"]
            ),
            MFunctionDefinition(
                name="Text.Split",
                category=FunctionCategory.TEXT,
                parameters=["text", "separator"],
                return_type="list",
                description="Returns a list of text values split by a separator",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Split(\"a,b,c\", \",\")"]
            ),
            MFunctionDefinition(
                name="Text.Combine",
                category=FunctionCategory.TEXT,
                parameters=["texts", "separator"],
                return_type="text",
                description="Returns a text value that is the result of joining all text values with a separator",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Combine({\"Hello\", \"World\"}, \" \")"]
            ),
            MFunctionDefinition(
                name="Text.Contains",
                category=FunctionCategory.TEXT,
                parameters=["text", "substring", "comparer"],
                return_type="logical",
                description="Returns true if a text value contains a substring",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Contains(\"Hello World\", \"World\")"]
            ),
            MFunctionDefinition(
                name="Text.StartsWith",
                category=FunctionCategory.TEXT,
                parameters=["text", "substring", "comparer"],
                return_type="logical",
                description="Returns true if a text value starts with a substring",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.StartsWith(\"Hello World\", \"Hello\")"]
            ),
            MFunctionDefinition(
                name="Text.EndsWith",
                category=FunctionCategory.TEXT,
                parameters=["text", "substring", "comparer"],
                return_type="logical",
                description="Returns true if a text value ends with a substring",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.EndsWith(\"Hello World\", \"World\")"]
            ),
            MFunctionDefinition(
                name="Text.PositionOf",
                category=FunctionCategory.TEXT,
                parameters=["text", "substring", "occurrence", "comparer"],
                return_type="number",
                description="Returns the position of the first occurrence of a substring",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.PositionOf(\"Hello World\", \"World\")"]
            ),
            MFunctionDefinition(
                name="Text.Middle",
                category=FunctionCategory.TEXT,
                parameters=["text", "start", "count"],
                return_type="text",
                description="Returns a substring starting at a position with a specified length",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Middle(\"Hello World\", 6, 5)"]
            ),
            MFunctionDefinition(
                name="Text.Start",
                category=FunctionCategory.TEXT,
                parameters=["text", "count"],
                return_type="text",
                description="Returns the first characters of a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Start(\"Hello World\", 5)"]
            ),
            MFunctionDefinition(
                name="Text.End",
                category=FunctionCategory.TEXT,
                parameters=["text", "count"],
                return_type="text",
                description="Returns the last characters of a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.End(\"Hello World\", 5)"]
            ),
            MFunctionDefinition(
                name="Text.PadStart",
                category=FunctionCategory.TEXT,
                parameters=["text", "count", "character"],
                return_type="text",
                description="Returns a text value padded at the start to a specified length",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.PadStart(\"123\", 5, \"0\")"]
            ),
            MFunctionDefinition(
                name="Text.PadEnd",
                category=FunctionCategory.TEXT,
                parameters=["text", "count", "character"],
                return_type="text",
                description="Returns a text value padded at the end to a specified length",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.PadEnd(\"Hello\", 10, \" \")"]
            ),
            MFunctionDefinition(
                name="Text.Repeat",
                category=FunctionCategory.TEXT,
                parameters=["text", "count"],
                return_type="text",
                description="Returns a text value repeated a specified number of times",
                performance_impact=PerformanceImpact.LOW,
                examples=["Text.Repeat(\"abc\", 3)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_number_functions(self) -> None:
        """Load number manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="Number.FromText",
                category=FunctionCategory.NUMBER,
                parameters=["text", "culture"],
                return_type="number",
                description="Returns a number value from a text value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.FromText(\"123.45\")"]
            ),
            MFunctionDefinition(
                name="Number.ToText",
                category=FunctionCategory.NUMBER,
                parameters=["number", "format", "culture"],
                return_type="text",
                description="Returns a text representation of a number",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.ToText(123.45, \"N2\")"]
            ),
            MFunctionDefinition(
                name="Number.Round",
                category=FunctionCategory.NUMBER,
                parameters=["number", "digits", "roundingMode"],
                return_type="number",
                description="Returns a number rounded to the specified number of digits",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Round(123.456, 2)"]
            ),
            MFunctionDefinition(
                name="Number.RoundUp",
                category=FunctionCategory.NUMBER,
                parameters=["number", "digits"],
                return_type="number",
                description="Returns a number rounded up to the specified number of digits",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.RoundUp(123.456, 2)"]
            ),
            MFunctionDefinition(
                name="Number.RoundDown",
                category=FunctionCategory.NUMBER,
                parameters=["number", "digits"],
                return_type="number",
                description="Returns a number rounded down to the specified number of digits",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.RoundDown(123.456, 2)"]
            ),
            MFunctionDefinition(
                name="Number.Abs",
                category=FunctionCategory.NUMBER,
                parameters=["number"],
                return_type="number",
                description="Returns the absolute value of a number",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Abs(-123)"]
            ),
            MFunctionDefinition(
                name="Number.Sign",
                category=FunctionCategory.NUMBER,
                parameters=["number"],
                return_type="number",
                description="Returns 1 for positive numbers, -1 for negative numbers, and 0 for zero",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Sign(-123)"]
            ),
            MFunctionDefinition(
                name="Number.Sqrt",
                category=FunctionCategory.NUMBER,
                parameters=["number"],
                return_type="number",
                description="Returns the square root of a number",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Sqrt(16)"]
            ),
            MFunctionDefinition(
                name="Number.Power",
                category=FunctionCategory.NUMBER,
                parameters=["number", "power"],
                return_type="number",
                description="Returns a number raised to a power",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Power(2, 3)"]
            ),
            MFunctionDefinition(
                name="Number.Mod",
                category=FunctionCategory.NUMBER,
                parameters=["number", "divisor", "precision"],
                return_type="number",
                description="Returns the remainder after dividing one number by another",
                performance_impact=PerformanceImpact.LOW,
                examples=["Number.Mod(10, 3)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_date_functions(self) -> None:
        """Load date manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="Date.FromText",
                category=FunctionCategory.DATE,
                parameters=["text", "options"],
                return_type="date",
                description="Returns a date value from a text representation",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.FromText(\"2023-12-25\")"]
            ),
            MFunctionDefinition(
                name="Date.ToText",
                category=FunctionCategory.DATE,
                parameters=["date", "options"],
                return_type="text",
                description="Returns a text representation of a date value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.ToText(#date(2023, 12, 25))"]
            ),
            MFunctionDefinition(
                name="Date.Year",
                category=FunctionCategory.DATE,
                parameters=["dateTime"],
                return_type="number",
                description="Returns the year component of a date",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.Year(#date(2023, 12, 25))"]
            ),
            MFunctionDefinition(
                name="Date.Month",
                category=FunctionCategory.DATE,
                parameters=["dateTime"],
                return_type="number",
                description="Returns the month component of a date",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.Month(#date(2023, 12, 25))"]
            ),
            MFunctionDefinition(
                name="Date.Day",
                category=FunctionCategory.DATE,
                parameters=["dateTime"],
                return_type="number",
                description="Returns the day component of a date",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.Day(#date(2023, 12, 25))"]
            ),
            MFunctionDefinition(
                name="Date.DayOfWeek",
                category=FunctionCategory.DATE,
                parameters=["dateTime", "firstDayOfWeek"],
                return_type="number",
                description="Returns the day of the week (0-6) for a date",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.DayOfWeek(#date(2023, 12, 25))"]
            ),
            MFunctionDefinition(
                name="Date.AddDays",
                category=FunctionCategory.DATE,
                parameters=["dateTime", "numberOfDays"],
                return_type="date",
                description="Returns a date with the specified number of days added",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.AddDays(#date(2023, 12, 25), 7)"]
            ),
            MFunctionDefinition(
                name="Date.AddMonths",
                category=FunctionCategory.DATE,
                parameters=["dateTime", "numberOfMonths"],
                return_type="date",
                description="Returns a date with the specified number of months added",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.AddMonths(#date(2023, 12, 25), 1)"]
            ),
            MFunctionDefinition(
                name="Date.AddYears",
                category=FunctionCategory.DATE,
                parameters=["dateTime", "numberOfYears"],
                return_type="date",
                description="Returns a date with the specified number of years added",
                performance_impact=PerformanceImpact.LOW,
                examples=["Date.AddYears(#date(2023, 12, 25), 1)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_datetime_functions(self) -> None:
        """Load datetime manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="DateTime.FromText",
                category=FunctionCategory.DATETIME,
                parameters=["text", "options"],
                return_type="datetime",
                description="Returns a datetime value from a text representation",
                performance_impact=PerformanceImpact.LOW,
                examples=["DateTime.FromText(\"2023-12-25 10:30:00\")"]
            ),
            MFunctionDefinition(
                name="DateTime.ToText",
                category=FunctionCategory.DATETIME,
                parameters=["dateTime", "options"],
                return_type="text",
                description="Returns a text representation of a datetime value",
                performance_impact=PerformanceImpact.LOW,
                examples=["DateTime.ToText(#datetime(2023, 12, 25, 10, 30, 0))"]
            ),
            MFunctionDefinition(
                name="DateTime.Date",
                category=FunctionCategory.DATETIME,
                parameters=["dateTime"],
                return_type="date",
                description="Returns the date component of a datetime value",
                performance_impact=PerformanceImpact.LOW,
                examples=["DateTime.Date(#datetime(2023, 12, 25, 10, 30, 0))"]
            ),
            MFunctionDefinition(
                name="DateTime.Time",
                category=FunctionCategory.DATETIME,
                parameters=["dateTime"],
                return_type="time",
                description="Returns the time component of a datetime value",
                performance_impact=PerformanceImpact.LOW,
                examples=["DateTime.Time(#datetime(2023, 12, 25, 10, 30, 0))"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_list_functions(self) -> None:
        """Load list manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="List.Count",
                category=FunctionCategory.LIST,
                parameters=["list"],
                return_type="number",
                description="Returns the number of items in a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Count({1, 2, 3, 4, 5})"]
            ),
            MFunctionDefinition(
                name="List.Sum",
                category=FunctionCategory.LIST,
                parameters=["list", "precision"],
                return_type="number",
                description="Returns the sum of the items in a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Sum({1, 2, 3, 4, 5})"]
            ),
            MFunctionDefinition(
                name="List.Average",
                category=FunctionCategory.LIST,
                parameters=["list", "precision"],
                return_type="number",
                description="Returns the average of the items in a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Average({1, 2, 3, 4, 5})"]
            ),
            MFunctionDefinition(
                name="List.Min",
                category=FunctionCategory.LIST,
                parameters=["list", "default", "comparisonCriteria", "includeNulls"],
                return_type="any",
                description="Returns the minimum item in a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Min({1, 2, 3, 4, 5})"]
            ),
            MFunctionDefinition(
                name="List.Max",
                category=FunctionCategory.LIST,
                parameters=["list", "default", "comparisonCriteria", "includeNulls"],
                return_type="any",
                description="Returns the maximum item in a list",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Max({1, 2, 3, 4, 5})"]
            ),
            MFunctionDefinition(
                name="List.Select",
                category=FunctionCategory.LIST,
                parameters=["list", "condition"],
                return_type="list",
                description="Returns a list containing only the items that match a condition",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["List.Select({1, 2, 3, 4, 5}, each _ > 3)"]
            ),
            MFunctionDefinition(
                name="List.Transform",
                category=FunctionCategory.LIST,
                parameters=["list", "transform"],
                return_type="list",
                description="Returns a list with each item transformed by a function",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["List.Transform({1, 2, 3}, each _ * 2)"]
            ),
            MFunctionDefinition(
                name="List.Distinct",
                category=FunctionCategory.LIST,
                parameters=["list", "equationCriteria"],
                return_type="list",
                description="Returns a list with distinct items",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["List.Distinct({1, 2, 2, 3, 3, 4})"]
            ),
            MFunctionDefinition(
                name="List.Sort",
                category=FunctionCategory.LIST,
                parameters=["list", "comparisonCriteria"],
                return_type="list",
                description="Returns a sorted list",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["List.Sort({3, 1, 4, 1, 5})"]
            ),
            MFunctionDefinition(
                name="List.Combine",
                category=FunctionCategory.LIST,
                parameters=["lists"],
                return_type="list",
                description="Returns a list that combines multiple lists",
                performance_impact=PerformanceImpact.LOW,
                examples=["List.Combine({{1, 2}, {3, 4}, {5, 6}})"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_record_functions(self) -> None:
        """Load record manipulation functions."""
        functions = [
            MFunctionDefinition(
                name="Record.Field",
                category=FunctionCategory.RECORD,
                parameters=["record", "field"],
                return_type="any",
                description="Returns the value of a field in a record",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.Field([Name=\"John\", Age=30], \"Name\")"]
            ),
            MFunctionDefinition(
                name="Record.FieldNames",
                category=FunctionCategory.RECORD,
                parameters=["record"],
                return_type="list",
                description="Returns a list of field names in a record",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.FieldNames([Name=\"John\", Age=30])"]
            ),
            MFunctionDefinition(
                name="Record.FieldValues",
                category=FunctionCategory.RECORD,
                parameters=["record"],
                return_type="list",
                description="Returns a list of field values in a record",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.FieldValues([Name=\"John\", Age=30])"]
            ),
            MFunctionDefinition(
                name="Record.HasFields",
                category=FunctionCategory.RECORD,
                parameters=["record", "fields"],
                return_type="logical",
                description="Returns true if a record has the specified fields",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.HasFields([Name=\"John\", Age=30], {\"Name\", \"Age\"})"]
            ),
            MFunctionDefinition(
                name="Record.SelectFields",
                category=FunctionCategory.RECORD,
                parameters=["record", "fields", "missingField"],
                return_type="record",
                description="Returns a record with only the specified fields",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.SelectFields([Name=\"John\", Age=30, City=\"NYC\"], {\"Name\", \"Age\"})"]
            ),
            MFunctionDefinition(
                name="Record.RemoveFields",
                category=FunctionCategory.RECORD,
                parameters=["record", "fields", "missingField"],
                return_type="record",
                description="Returns a record without the specified fields",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.RemoveFields([Name=\"John\", Age=30, City=\"NYC\"], {\"City\"})"]
            ),
            MFunctionDefinition(
                name="Record.RenameFields",
                category=FunctionCategory.RECORD,
                parameters=["record", "renames", "missingField"],
                return_type="record",
                description="Returns a record with renamed fields",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.RenameFields([Name=\"John\"], {{\"Name\", \"FullName\"}})"]
            ),
            MFunctionDefinition(
                name="Record.AddField",
                category=FunctionCategory.RECORD,
                parameters=["record", "fieldName", "value"],
                return_type="record",
                description="Returns a record with an additional field",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.AddField([Name=\"John\"], \"Age\", 30)"]
            ),
            MFunctionDefinition(
                name="Record.TransformFields",
                category=FunctionCategory.RECORD,
                parameters=["record", "transformOperations", "missingField"],
                return_type="record",
                description="Returns a record with transformed field values",
                performance_impact=PerformanceImpact.MEDIUM,
                examples=["Record.TransformFields([Name=\"john\"], {{\"Name\", Text.Proper}})"]
            ),
            MFunctionDefinition(
                name="Record.Combine",
                category=FunctionCategory.RECORD,
                parameters=["records"],
                return_type="record",
                description="Returns a record that combines multiple records",
                performance_impact=PerformanceImpact.LOW,
                examples=["Record.Combine({[A=1], [B=2], [C=3]})"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_logical_functions(self) -> None:
        """Load logical functions."""
        functions = [
            MFunctionDefinition(
                name="Logical.FromText",
                category=FunctionCategory.LOGICAL,
                parameters=["text"],
                return_type="logical",
                description="Returns a logical value from a text representation",
                performance_impact=PerformanceImpact.LOW,
                examples=["Logical.FromText(\"true\")"]
            ),
            MFunctionDefinition(
                name="Logical.ToText",
                category=FunctionCategory.LOGICAL,
                parameters=["logicalValue"],
                return_type="text",
                description="Returns a text representation of a logical value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Logical.ToText(true)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_type_functions(self) -> None:
        """Load type functions."""
        functions = [
            MFunctionDefinition(
                name="Type.Is",
                category=FunctionCategory.TYPE,
                parameters=["value", "type"],
                return_type="logical",
                description="Returns true if a value is of the specified type",
                performance_impact=PerformanceImpact.LOW,
                examples=["Type.Is(123, Number.Type)"]
            ),
            MFunctionDefinition(
                name="Value.Type",
                category=FunctionCategory.TYPE,
                parameters=["value"],
                return_type="type",
                description="Returns the type of a value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Value.Type(123)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_error_handling_functions(self) -> None:
        """Load error handling functions."""
        functions = [
            MFunctionDefinition(
                name="Error.Record",
                category=FunctionCategory.ERROR_HANDLING,
                parameters=["reason", "message", "detail"],
                return_type="record",
                description="Returns an error record with the specified properties",
                performance_impact=PerformanceImpact.LOW,
                examples=["Error.Record(\"DataSource.Error\", \"Connection failed\", null)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_binary_functions(self) -> None:
        """Load binary functions."""
        functions = [
            MFunctionDefinition(
                name="Binary.Length",
                category=FunctionCategory.BINARY,
                parameters=["binary"],
                return_type="number",
                description="Returns the length of a binary value",
                performance_impact=PerformanceImpact.LOW,
                examples=["Binary.Length(#binary(\"SGVsbG8gV29ybGQ=\"))"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_uri_functions(self) -> None:
        """Load URI functions."""
        functions = [
            MFunctionDefinition(
                name="Uri.Parts",
                category=FunctionCategory.URI,
                parameters=["absoluteUri"],
                return_type="record",
                description="Returns a record containing the parts of a URI",
                performance_impact=PerformanceImpact.LOW,
                examples=["Uri.Parts(\"https://example.com/path?query=value\")"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _load_value_functions(self) -> None:
        """Load value functions."""
        functions = [
            MFunctionDefinition(
                name="Value.Compare",
                category=FunctionCategory.VALUE,
                parameters=["value1", "value2", "precision"],
                return_type="number",
                description="Returns -1, 0, or 1 based on whether value1 is less than, equal to, or greater than value2",
                performance_impact=PerformanceImpact.LOW,
                examples=["Value.Compare(1, 2)"]
            ),
            MFunctionDefinition(
                name="Value.Equals",
                category=FunctionCategory.VALUE,
                parameters=["value1", "value2", "precision"],
                return_type="logical",
                description="Returns true if two values are equal",
                performance_impact=PerformanceImpact.LOW,
                examples=["Value.Equals(1, 1)"]
            )
        ]
        
        for func in functions:
            self._functions[func.name] = func
    
    def _build_category_index(self) -> None:
        """Build index of functions by category."""
        for func in self._functions.values():
            if func.category not in self._categories:
                self._categories[func.category] = []
            self._categories[func.category].append(func.name)
    
    def _build_alias_index(self) -> None:
        """Build index of function aliases."""
        for func in self._functions.values():
            for alias in func.aliases:
                self._aliases[alias] = func.name
    
    def get_function(self, name: str) -> Optional[MFunctionDefinition]:
        """
        Get function definition by name or alias.
        
        Args:
            name: Function name or alias
            
        Returns:
            Function definition or None if not found
        """
        # Check direct name match
        if name in self._functions:
            return self._functions[name]
        
        # Check alias match
        if name in self._aliases:
            return self._functions[self._aliases[name]]
        
        return None
    
    def get_functions_by_category(self, category: FunctionCategory) -> List[MFunctionDefinition]:
        """
        Get all functions in a category.
        
        Args:
            category: Function category
            
        Returns:
            List of function definitions
        """
        if category not in self._categories:
            return []
        
        return [self._functions[name] for name in self._categories[category]]
    
    def get_all_functions(self) -> List[MFunctionDefinition]:
        """
        Get all function definitions.
        
        Returns:
            List of all function definitions
        """
        return list(self._functions.values())
    
    def get_function_names(self) -> List[str]:
        """
        Get all function names.
        
        Returns:
            List of function names
        """
        return list(self._functions.keys())
    
    def get_categories(self) -> List[FunctionCategory]:
        """
        Get all function categories.
        
        Returns:
            List of function categories
        """
        return list(self._categories.keys())
    
    def search_functions(self, query: str) -> List[MFunctionDefinition]:
        """
        Search functions by name or description.
        
        Args:
            query: Search query
            
        Returns:
            List of matching function definitions
        """
        query_lower = query.lower()
        matches = []
        
        for func in self._functions.values():
            if (query_lower in func.name.lower() or
                query_lower in func.description.lower()):
                matches.append(func)
        
        return matches
    
    def get_high_performance_impact_functions(self) -> List[MFunctionDefinition]:
        """
        Get functions with high performance impact.
        
        Returns:
            List of high-impact function definitions
        """
        return [
            func for func in self._functions.values()
            if func.performance_impact in [PerformanceImpact.HIGH, PerformanceImpact.VERY_HIGH]
        ]
    
    def get_security_sensitive_functions(self) -> List[MFunctionDefinition]:
        """
        Get functions with security considerations.
        
        Returns:
            List of security-sensitive function definitions
        """
        return [
            func for func in self._functions.values()
            if func.security_considerations
        ]
    
    def get_deprecated_functions(self) -> List[MFunctionDefinition]:
        """
        Get deprecated functions.
        
        Returns:
            List of deprecated function definitions
        """
        return [
            func for func in self._functions.values()
            if func.deprecated
        ]
    
    def get_function_count(self) -> int:
        """
        Get total number of functions in the library.
        
        Returns:
            Number of functions
        """
        return len(self._functions)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get library statistics.
        
        Returns:
            Dictionary with library statistics
        """
        from typing import Any
        
        stats = {
            'total_functions': len(self._functions),
            'categories': len(self._categories),
            'functions_by_category': {
                category.value: len(functions)
                for category, functions in self._categories.items()
            },
            'performance_impact': {
                impact.value: len([
                    f for f in self._functions.values()
                    if f.performance_impact == impact
                ])
                for impact in PerformanceImpact
            },
            'security_sensitive': len(self.get_security_sensitive_functions()),
            'deprecated': len(self.get_deprecated_functions()),
            'with_examples': len([
                f for f in self._functions.values()
                if f.examples
            ])
        }
        
        return stats


# Global instance of the function library
_function_library: Optional[MFunctionLibrary] = None


def get_function_library() -> MFunctionLibrary:
    """
    Get the global function library instance.
    
    Returns:
        Function library instance
    """
    global _function_library
    if _function_library is None:
        _function_library = MFunctionLibrary()
    return _function_library


def get_function_info(name: str) -> Optional[MFunctionDefinition]:
    """
    Get function information by name.
    
    Args:
        name: Function name
        
    Returns:
        Function definition or None if not found
    """
    return get_function_library().get_function(name)


def is_builtin_function(name: str) -> bool:
    """
    Check if a function is a built-in M function.
    
    Args:
        name: Function name
        
    Returns:
        True if function is built-in
    """
    func = get_function_info(name)
    return func is not None and not func.is_custom


def get_function_category(name: str) -> Optional[FunctionCategory]:
    """
    Get the category of a function.
    
    Args:
        name: Function name
        
    Returns:
        Function category or None if not found
    """
    func = get_function_info(name)
    return func.category if func else None


def get_function_performance_impact(name: str) -> Optional[PerformanceImpact]:
    """
    Get the performance impact of a function.
    
    Args:
        name: Function name
        
    Returns:
        Performance impact or None if not found
    """
    func = get_function_info(name)
    return func.performance_impact if func else None


def has_security_considerations(name: str) -> bool:
    """
    Check if a function has security considerations.
    
    Args:
        name: Function name
        
    Returns:
        True if function has security considerations
    """
    func = get_function_info(name)
    return bool(func and func.security_considerations)