"""
Abstract Syntax Tree node definitions for M language parsing.

This module defines the AST node classes that represent the structure
of parsed M language code, providing a rich object model for analysis.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union
from enum import Enum


class NodeType(str, Enum):
    """AST node types for M language constructs."""
    # Literals
    NULL_LITERAL = "null_literal"
    LOGICAL_LITERAL = "logical_literal"
    NUMBER_LITERAL = "number_literal"
    TEXT_LITERAL = "text_literal"
    DATE_LITERAL = "date_literal"
    DATETIME_LITERAL = "datetime_literal"
    DURATION_LITERAL = "duration_literal"
    BINARY_LITERAL = "binary_literal"
    
    # Expressions
    IDENTIFIER = "identifier"
    FUNCTION_CALL = "function_call"
    FIELD_ACCESS = "field_access"
    ITEM_ACCESS = "item_access"
    BINARY_OPERATION = "binary_operation"
    UNARY_OPERATION = "unary_operation"
    
    # Complex expressions
    LIST_EXPRESSION = "list_expression"
    RECORD_EXPRESSION = "record_expression"
    TABLE_EXPRESSION = "table_expression"
    FUNCTION_EXPRESSION = "function_expression"
    LET_EXPRESSION = "let_expression"
    IF_EXPRESSION = "if_expression"
    TRY_EXPRESSION = "try_expression"
    ERROR_EXPRESSION = "error_expression"
    
    # Structural
    SECTION = "section"
    VARIABLE_ASSIGNMENT = "variable_assignment"
    PARAMETER = "parameter"
    RECORD_FIELD = "record_field"


@dataclass
class ASTNode(ABC):
    """Base class for all AST nodes."""
    node_type: NodeType
    line: Optional[int] = None
    column: Optional[int] = None
    
    @abstractmethod
    def accept(self, visitor: 'ASTVisitor') -> Any:
        """Accept a visitor for traversal."""
        pass


@dataclass
class LiteralNode(ASTNode):
    """Base class for literal values."""
    value: Any
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_literal(self)


@dataclass
class NullLiteralNode(LiteralNode):
    """Null literal node."""
    def __init__(self, line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.NULL_LITERAL, line, column, None)


@dataclass
class LogicalLiteralNode(LiteralNode):
    """Boolean literal node."""
    def __init__(self, value: bool, line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.LOGICAL_LITERAL, line, column, value)


@dataclass
class NumberLiteralNode(LiteralNode):
    """Number literal node."""
    def __init__(self, value: Union[int, float], line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.NUMBER_LITERAL, line, column, value)


@dataclass
class TextLiteralNode(LiteralNode):
    """Text literal node."""
    def __init__(self, value: str, line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.TEXT_LITERAL, line, column, value)


@dataclass
class DateLiteralNode(LiteralNode):
    """Date literal node."""
    year: int
    month: int
    day: int
    
    def __init__(self, year: int, month: int, day: int, line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.DATE_LITERAL, line, column, (year, month, day))
        self.year = year
        self.month = month
        self.day = day


@dataclass
class DateTimeLiteralNode(LiteralNode):
    """DateTime literal node."""
    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: int
    
    def __init__(self, year: int, month: int, day: int, hour: int, minute: int, second: int,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.DATETIME_LITERAL, line, column, (year, month, day, hour, minute, second))
        self.year = year
        self.month = month
        self.day = day
        self.hour = hour
        self.minute = minute
        self.second = second


@dataclass
class IdentifierNode(ASTNode):
    """Identifier node."""
    name: str
    
    def __init__(self, name: str, line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.IDENTIFIER, line, column)
        self.name = name
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_identifier(self)


@dataclass
class BinaryOperationNode(ASTNode):
    """Binary operation node."""
    operator: str
    left: ASTNode
    right: ASTNode
    
    def __init__(self, operator: str, left: ASTNode, right: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.BINARY_OPERATION, line, column)
        self.operator = operator
        self.left = left
        self.right = right
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_binary_operation(self)


@dataclass
class UnaryOperationNode(ASTNode):
    """Unary operation node."""
    operator: str
    operand: ASTNode
    
    def __init__(self, operator: str, operand: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.UNARY_OPERATION, line, column)
        self.operator = operator
        self.operand = operand
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_unary_operation(self)


@dataclass
class FunctionCallNode(ASTNode):
    """Function call node."""
    function: ASTNode
    arguments: List[ASTNode]
    
    def __init__(self, function: ASTNode, arguments: List[ASTNode],
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.FUNCTION_CALL, line, column)
        self.function = function
        self.arguments = arguments
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_function_call(self)


@dataclass
class FieldAccessNode(ASTNode):
    """Field access node."""
    object: ASTNode
    field: str
    optional: bool = False
    
    def __init__(self, object: ASTNode, field: str, optional: bool = False,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.FIELD_ACCESS, line, column)
        self.object = object
        self.field = field
        self.optional = optional
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_field_access(self)


@dataclass
class ItemAccessNode(ASTNode):
    """Item access node."""
    object: ASTNode
    index: ASTNode
    
    def __init__(self, object: ASTNode, index: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.ITEM_ACCESS, line, column)
        self.object = object
        self.index = index
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_item_access(self)


@dataclass
class ListExpressionNode(ASTNode):
    """List expression node."""
    items: List[ASTNode]
    
    def __init__(self, items: List[ASTNode],
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.LIST_EXPRESSION, line, column)
        self.items = items
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_list_expression(self)


@dataclass
class RecordFieldNode(ASTNode):
    """Record field node."""
    name: str
    value: ASTNode
    
    def __init__(self, name: str, value: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.RECORD_FIELD, line, column)
        self.name = name
        self.value = value
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_record_field(self)


@dataclass
class RecordExpressionNode(ASTNode):
    """Record expression node."""
    fields: List[RecordFieldNode]
    
    def __init__(self, fields: List[RecordFieldNode],
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.RECORD_EXPRESSION, line, column)
        self.fields = fields
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_record_expression(self)


@dataclass
class ParameterNode(ASTNode):
    """Function parameter node."""
    name: str
    type_annotation: Optional[ASTNode] = None
    
    def __init__(self, name: str, type_annotation: Optional[ASTNode] = None,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.PARAMETER, line, column)
        self.name = name
        self.type_annotation = type_annotation
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_parameter(self)


@dataclass
class FunctionExpressionNode(ASTNode):
    """Function expression node."""
    parameters: List[ParameterNode]
    body: ASTNode
    
    def __init__(self, parameters: List[ParameterNode], body: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.FUNCTION_EXPRESSION, line, column)
        self.parameters = parameters
        self.body = body
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_function_expression(self)


@dataclass
class VariableAssignmentNode(ASTNode):
    """Variable assignment node."""
    name: str
    value: ASTNode
    
    def __init__(self, name: str, value: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.VARIABLE_ASSIGNMENT, line, column)
        self.name = name
        self.value = value
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_variable_assignment(self)


@dataclass
class LetExpressionNode(ASTNode):
    """Let expression node."""
    variables: List[VariableAssignmentNode]
    body: ASTNode
    
    def __init__(self, variables: List[VariableAssignmentNode], body: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.LET_EXPRESSION, line, column)
        self.variables = variables
        self.body = body
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_let_expression(self)


@dataclass
class IfExpressionNode(ASTNode):
    """If expression node."""
    condition: ASTNode
    then_expr: ASTNode
    else_expr: ASTNode
    
    def __init__(self, condition: ASTNode, then_expr: ASTNode, else_expr: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.IF_EXPRESSION, line, column)
        self.condition = condition
        self.then_expr = then_expr
        self.else_expr = else_expr
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_if_expression(self)


@dataclass
class TryExpressionNode(ASTNode):
    """Try expression node."""
    try_expr: ASTNode
    otherwise_expr: Optional[ASTNode] = None
    
    def __init__(self, try_expr: ASTNode, otherwise_expr: Optional[ASTNode] = None,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.TRY_EXPRESSION, line, column)
        self.try_expr = try_expr
        self.otherwise_expr = otherwise_expr
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_try_expression(self)


@dataclass
class ErrorExpressionNode(ASTNode):
    """Error expression node."""
    message: ASTNode
    
    def __init__(self, message: ASTNode,
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.ERROR_EXPRESSION, line, column)
        self.message = message
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_error_expression(self)


@dataclass
class SectionNode(ASTNode):
    """Section node."""
    name: str
    members: List[VariableAssignmentNode]
    
    def __init__(self, name: str, members: List[VariableAssignmentNode],
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.SECTION, line, column)
        self.name = name
        self.members = members
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_section(self)


@dataclass
class DocumentNode(ASTNode):
    """Document root node."""
    sections: List[SectionNode]
    expressions: List[ASTNode]
    
    def __init__(self, sections: List[SectionNode], expressions: List[ASTNode],
                 line: Optional[int] = None, column: Optional[int] = None):
        super().__init__(NodeType.SECTION, line, column)  # Using SECTION as document type
        self.sections = sections
        self.expressions = expressions
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        return visitor.visit_document(self)


class ASTVisitor(ABC):
    """Abstract visitor for AST traversal."""
    
    @abstractmethod
    def visit_literal(self, node: LiteralNode) -> Any:
        pass
    
    @abstractmethod
    def visit_identifier(self, node: IdentifierNode) -> Any:
        pass
    
    @abstractmethod
    def visit_binary_operation(self, node: BinaryOperationNode) -> Any:
        pass
    
    @abstractmethod
    def visit_unary_operation(self, node: UnaryOperationNode) -> Any:
        pass
    
    @abstractmethod
    def visit_function_call(self, node: FunctionCallNode) -> Any:
        pass
    
    @abstractmethod
    def visit_field_access(self, node: FieldAccessNode) -> Any:
        pass
    
    @abstractmethod
    def visit_item_access(self, node: ItemAccessNode) -> Any:
        pass
    
    @abstractmethod
    def visit_list_expression(self, node: ListExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_record_field(self, node: RecordFieldNode) -> Any:
        pass
    
    @abstractmethod
    def visit_record_expression(self, node: RecordExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_parameter(self, node: ParameterNode) -> Any:
        pass
    
    @abstractmethod
    def visit_function_expression(self, node: FunctionExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_variable_assignment(self, node: VariableAssignmentNode) -> Any:
        pass
    
    @abstractmethod
    def visit_let_expression(self, node: LetExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_if_expression(self, node: IfExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_try_expression(self, node: TryExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_error_expression(self, node: ErrorExpressionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_section(self, node: SectionNode) -> Any:
        pass
    
    @abstractmethod
    def visit_document(self, node: DocumentNode) -> Any:
        pass