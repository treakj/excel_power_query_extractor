"""
M language code parser for Excel Power Query Extractor.

This module provides parsing capabilities for M language code,
building Abstract Syntax Trees and extracting code structure.
"""

import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import structlog
from lark import Lark, Token, Tree, Transformer, v_args
from lark.exceptions import LarkError, ParseError, UnexpectedInput

from ..core.exceptions import ParsingError
from ..core.models import MCodeAST, MCodeStep
from ..utils.config import ConfigurationManager
from ..utils.logging import get_logger
from .ast_nodes import *


logger = get_logger(__name__)


class MCodeTransformer(Transformer):
    """
    Transformer to convert Lark parse tree to custom AST nodes.
    
    This class transforms the generic Lark parse tree into our
    domain-specific AST node structure for M language analysis.
    """
    
    def __init__(self):
        super().__init__()
        self._current_line = 1
        self._current_column = 1
    
    def _get_position(self, token: Token) -> Tuple[int, int]:
        """Get line and column position from token."""
        if hasattr(token, 'line') and hasattr(token, 'column'):
            return token.line, token.column
        return self._current_line, self._current_column
    
    # Document structure
    def document(self, items):
        """Transform document node."""
        sections = []
        expressions = []
        
        for item in items:
            if isinstance(item, SectionNode):
                sections.append(item)
            else:
                expressions.append(item)
        
        return DocumentNode(sections, expressions)
    
    def section(self, items):
        """Transform section node."""
        name = items[0].name if isinstance(items[0], IdentifierNode) else str(items[0])
        members = items[1:] if len(items) > 1 else []
        return SectionNode(name, members)
    
    def section_member(self, items):
        """Transform section member."""
        # Handle shared modifier
        start_idx = 1 if len(items) > 2 else 0
        name = items[start_idx].name if isinstance(items[start_idx], IdentifierNode) else str(items[start_idx])
        value = items[start_idx + 1]
        return VariableAssignmentNode(name, value)
    
    # Literals
    def null_literal(self, items):
        """Transform null literal."""
        return NullLiteralNode()
    
    def logical_literal(self, items):
        """Transform boolean literal."""
        value = str(items[0]).lower() == 'true'
        return LogicalLiteralNode(value)
    
    def number_literal(self, items):
        """Transform number literal."""
        value_str = str(items[0])
        if '.' in value_str or 'e' in value_str.lower():
            value = float(value_str)
        else:
            value = int(value_str)
        return NumberLiteralNode(value)
    
    def text_literal(self, items):
        """Transform text literal."""
        # Remove quotes and handle escape sequences
        value = str(items[0])[1:-1]  # Remove surrounding quotes
        value = value.replace('\\"', '"').replace('\\\\', '\\')
        return TextLiteralNode(value)
    
    def date_literal(self, items):
        """Transform date literal."""
        year = int(str(items[0]))
        month = int(str(items[1]))
        day = int(str(items[2]))
        return DateLiteralNode(year, month, day)
    
    def datetime_literal(self, items):
        """Transform datetime literal."""
        year = int(str(items[0]))
        month = int(str(items[1]))
        day = int(str(items[2]))
        hour = int(str(items[3]))
        minute = int(str(items[4]))
        second = int(str(items[5]))
        return DateTimeLiteralNode(year, month, day, hour, minute, second)
    
    # Identifiers
    def identifier(self, items):
        """Transform identifier."""
        name = str(items[0])
        # Handle quoted identifiers
        if name.startswith('#"') and name.endswith('"'):
            name = name[2:-1]
        return IdentifierNode(name)
    
    # Expressions
    def logical_or_expression(self, items):
        """Transform logical OR expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        for i in range(1, len(items), 2):
            operator = "or"
            right = items[i + 1] if i + 1 < len(items) else items[i]
            result = BinaryOperationNode(operator, result, right)
        return result
    
    def logical_and_expression(self, items):
        """Transform logical AND expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        for i in range(1, len(items), 2):
            operator = "and"
            right = items[i + 1] if i + 1 < len(items) else items[i]
            result = BinaryOperationNode(operator, result, right)
        return result
    
    def equality_expression(self, items):
        """Transform equality expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                operator = str(items[i])
                right = items[i + 1]
                result = BinaryOperationNode(operator, result, right)
                i += 2
            else:
                i += 1
        return result
    
    def relational_expression(self, items):
        """Transform relational expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                operator = str(items[i])
                right = items[i + 1]
                result = BinaryOperationNode(operator, result, right)
                i += 2
            else:
                i += 1
        return result
    
    def additive_expression(self, items):
        """Transform additive expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                operator = str(items[i])
                right = items[i + 1]
                result = BinaryOperationNode(operator, result, right)
                i += 2
            else:
                i += 1
        return result
    
    def multiplicative_expression(self, items):
        """Transform multiplicative expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        i = 1
        while i < len(items):
            if isinstance(items[i], Token):
                operator = str(items[i])
                right = items[i + 1]
                result = BinaryOperationNode(operator, result, right)
                i += 2
            else:
                i += 1
        return result
    
    def unary_expression(self, items):
        """Transform unary expression."""
        if len(items) == 1:
            return items[0]
        
        operator = str(items[0])
        operand = items[1]
        return UnaryOperationNode(operator, operand)
    
    def postfix_expression(self, items):
        """Transform postfix expression."""
        if len(items) == 1:
            return items[0]
        
        result = items[0]
        for i in range(1, len(items)):
            if isinstance(items[i], FunctionCallNode):
                # Update function reference
                items[i].function = result
                result = items[i]
            elif isinstance(items[i], FieldAccessNode):
                # Update object reference
                items[i].object = result
                result = items[i]
            elif isinstance(items[i], ItemAccessNode):
                # Update object reference
                items[i].object = result
                result = items[i]
        
        return result
    
    def function_call(self, items):
        """Transform function call."""
        arguments = items[0] if items else []
        return FunctionCallNode(None, arguments)  # Function will be set by postfix_expression
    
    def argument_list(self, items):
        """Transform argument list."""
        return list(items)
    
    def field_access(self, items):
        """Transform field access."""
        field_name = items[0]
        if isinstance(field_name, IdentifierNode):
            field_name = field_name.name
        elif isinstance(field_name, TextLiteralNode):
            field_name = field_name.value
        else:
            field_name = str(field_name)
        
        optional = len(items) > 1 and str(items[1]) == "?"
        return FieldAccessNode(None, field_name, optional)  # Object will be set by postfix_expression
    
    def item_access(self, items):
        """Transform item access."""
        index = items[0]
        return ItemAccessNode(None, index)  # Object will be set by postfix_expression
    
    # Complex expressions
    def list_expression(self, items):
        """Transform list expression."""
        items_list = items[0] if items else []
        return ListExpressionNode(items_list)
    
    def list_items(self, items):
        """Transform list items."""
        return list(items)
    
    def record_expression(self, items):
        """Transform record expression."""
        fields = items[0] if items else []
        return RecordExpressionNode(fields)
    
    def record_fields(self, items):
        """Transform record fields."""
        return list(items)
    
    def record_field(self, items):
        """Transform record field."""
        name = items[0]
        if isinstance(name, IdentifierNode):
            name = name.name
        elif isinstance(name, TextLiteralNode):
            name = name.value
        else:
            name = str(name)
        
        value = items[1]
        return RecordFieldNode(name, value)
    
    def function_expression(self, items):
        """Transform function expression."""
        parameters = items[0] if len(items) > 1 else []
        body = items[-1]
        return FunctionExpressionNode(parameters, body)
    
    def parameter_list(self, items):
        """Transform parameter list."""
        return list(items)
    
    def parameter(self, items):
        """Transform parameter."""
        name = items[0].name if isinstance(items[0], IdentifierNode) else str(items[0])
        type_annotation = items[1] if len(items) > 1 else None
        return ParameterNode(name, type_annotation)
    
    def let_expression(self, items):
        """Transform let expression."""
        variables = items[0]
        body = items[1]
        return LetExpressionNode(variables, body)
    
    def variable_list(self, items):
        """Transform variable list."""
        return list(items)
    
    def variable(self, items):
        """Transform variable assignment."""
        name = items[0].name if isinstance(items[0], IdentifierNode) else str(items[0])
        value = items[1]
        return VariableAssignmentNode(name, value)
    
    def if_expression(self, items):
        """Transform if expression."""
        condition = items[0]
        then_expr = items[1]
        else_expr = items[2]
        return IfExpressionNode(condition, then_expr, else_expr)
    
    def try_expression(self, items):
        """Transform try expression."""
        try_expr = items[0]
        otherwise_expr = items[1] if len(items) > 1 else None
        return TryExpressionNode(try_expr, otherwise_expr)
    
    def error_expression(self, items):
        """Transform error expression."""
        message = items[0]
        return ErrorExpressionNode(message)
    
    def parenthesized_expression(self, items):
        """Transform parenthesized expression."""
        return items[0]


class MCodeAnalysisVisitor(ASTVisitor):
    """
    Visitor for analyzing M code AST and extracting information.
    
    This visitor traverses the AST and collects information about
    functions, variables, data sources, and other code elements.
    """
    
    def __init__(self):
        self.functions_used: Set[str] = set()
        self.variables: Set[str] = set()
        self.data_sources: Set[str] = set()
        self.parameters: Set[str] = set()
        self.steps: List[Dict[str, Any]] = []
        self.custom_functions: Set[str] = set()
        self.dependencies: Set[str] = set()
        
        # Data source patterns
        self.data_source_patterns = {
            r'Excel\.Workbook': 'Excel',
            r'Csv\.Document': 'CSV',
            r'Json\.Document': 'JSON',
            r'Xml\.Document': 'XML',
            r'Web\.Contents': 'Web',
            r'OData\.Feed': 'OData',
            r'Sql\.Database': 'SQL Server',
            r'Oracle\.Database': 'Oracle',
            r'MySql\.Database': 'MySQL',
            r'PostgreSQL\.Database': 'PostgreSQL',
            r'Folder\.Contents': 'Folder',
            r'File\.Contents': 'File',
            r'SharePoint\.Contents': 'SharePoint',
            r'AzureStorage\.Blobs': 'Azure Storage',
        }
    
    def visit_literal(self, node: LiteralNode) -> Any:
        return node.value
    
    def visit_identifier(self, node: IdentifierNode) -> Any:
        self.variables.add(node.name)
        return node.name
    
    def visit_binary_operation(self, node: BinaryOperationNode) -> Any:
        left = node.left.accept(self)
        right = node.right.accept(self)
        return f"({left} {node.operator} {right})"
    
    def visit_unary_operation(self, node: UnaryOperationNode) -> Any:
        operand = node.operand.accept(self)
        return f"{node.operator}{operand}"
    
    def visit_function_call(self, node: FunctionCallNode) -> Any:
        function_name = node.function.accept(self) if node.function else "unknown"
        
        # Record function usage
        if isinstance(function_name, str):
            self.functions_used.add(function_name)
            
            # Check for data source functions
            for pattern, source_type in self.data_source_patterns.items():
                if re.match(pattern, function_name, re.IGNORECASE):
                    self.data_sources.add(source_type)
                    break
        
        # Process arguments
        args = []
        for arg in node.arguments:
            args.append(arg.accept(self))
        
        return f"{function_name}({', '.join(str(arg) for arg in args)})"
    
    def visit_field_access(self, node: FieldAccessNode) -> Any:
        obj = node.object.accept(self) if node.object else "unknown"
        return f"{obj}[{node.field}]"
    
    def visit_item_access(self, node: ItemAccessNode) -> Any:
        obj = node.object.accept(self) if node.object else "unknown"
        index = node.index.accept(self)
        return f"{obj}{{{index}}}"
    
    def visit_list_expression(self, node: ListExpressionNode) -> Any:
        items = [item.accept(self) for item in node.items]
        return f"{{{', '.join(str(item) for item in items)}}}"
    
    def visit_record_field(self, node: RecordFieldNode) -> Any:
        value = node.value.accept(self)
        return f"{node.name} = {value}"
    
    def visit_record_expression(self, node: RecordExpressionNode) -> Any:
        fields = [field.accept(self) for field in node.fields]
        return f"[{', '.join(str(field) for field in fields)}]"
    
    def visit_parameter(self, node: ParameterNode) -> Any:
        self.parameters.add(node.name)
        return node.name
    
    def visit_function_expression(self, node: FunctionExpressionNode) -> Any:
        params = [param.accept(self) for param in node.parameters]
        body = node.body.accept(self)
        return f"({', '.join(str(param) for param in params)}) => {body}"
    
    def visit_variable_assignment(self, node: VariableAssignmentNode) -> Any:
        self.variables.add(node.name)
        value = node.value.accept(self)
        
        # Record as a step
        step = {
            'step_name': node.name,
            'expression': str(value),
            'depends_on': [],
            'step_type': 'assignment'
        }
        self.steps.append(step)
        
        return f"{node.name} = {value}"
    
    def visit_let_expression(self, node: LetExpressionNode) -> Any:
        variables = [var.accept(self) for var in node.variables]
        body = node.body.accept(self)
        return f"let {', '.join(str(var) for var in variables)} in {body}"
    
    def visit_if_expression(self, node: IfExpressionNode) -> Any:
        condition = node.condition.accept(self)
        then_expr = node.then_expr.accept(self)
        else_expr = node.else_expr.accept(self)
        return f"if {condition} then {then_expr} else {else_expr}"
    
    def visit_try_expression(self, node: TryExpressionNode) -> Any:
        try_expr = node.try_expr.accept(self)
        if node.otherwise_expr:
            otherwise_expr = node.otherwise_expr.accept(self)
            return f"try {try_expr} otherwise {otherwise_expr}"
        return f"try {try_expr}"
    
    def visit_error_expression(self, node: ErrorExpressionNode) -> Any:
        message = node.message.accept(self)
        return f"error {message}"
    
    def visit_section(self, node: SectionNode) -> Any:
        members = [member.accept(self) for member in node.members]
        return f"section {node.name}; {'; '.join(str(member) for member in members)}"
    
    def visit_document(self, node: DocumentNode) -> Any:
        sections = [section.accept(self) for section in node.sections]
        expressions = [expr.accept(self) for expr in node.expressions]
        return sections + expressions


class MCodeParser:
    """
    M language code parser using Lark grammar.
    
    Parses M language code into Abstract Syntax Trees (AST) and
    extracts structural information like functions, variables, and data sources.
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize M code parser.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self._initialized = False
        self._parser: Optional[Lark] = None
        self._transformer = MCodeTransformer()
        self._grammar_path = Path(__file__).parent / "m_grammar.lark"
    
    async def initialize(self) -> None:
        """Initialize the M code parser and grammar."""
        if self._initialized:
            return
        
        logger.info("Initializing M code parser")
        
        try:
            # Load grammar file
            if not self._grammar_path.exists():
                raise ParsingError(f"Grammar file not found: {self._grammar_path}")
            
            with open(self._grammar_path, 'r', encoding='utf-8') as f:
                grammar_content = f.read()
            
            # Initialize Lark parser
            self._parser = Lark(
                grammar_content,
                parser='lalr',  # Use LALR parser for better performance
                transformer=self._transformer,
                start='start',
                debug=False,
                propagate_positions=True,
                maybe_placeholders=False
            )
            
            self._initialized = True
            logger.info("M code parser initialized successfully")
            
        except Exception as e:
            logger.error("M code parser initialization failed", error=str(e))
            raise ParsingError(f"Parser initialization failed: {e}")
    
    async def cleanup(self) -> None:
        """Clean up parser resources."""
        logger.info("Cleaning up M code parser")
        self._initialized = False
        self._parser = None
    
    async def parse_code(self, m_code: str, connection_id: str) -> MCodeAST:
        """
        Parse M language code into AST.
        
        Args:
            m_code: M language code to parse
            connection_id: ID of the connection this code belongs to
            
        Returns:
            MCodeAST object with parsed structure
            
        Raises:
            ParsingError: If parsing fails
        """
        if not self._initialized:
            await self.initialize()
        
        if not self._parser:
            raise ParsingError("Parser not initialized")
        
        logger.debug("Parsing M code", connection_id=connection_id, code_length=len(m_code))
        
        start_time = time.time()
        
        try:
            # Clean and preprocess the M code
            cleaned_code = self._preprocess_code(m_code)
            
            # Parse the code
            parse_tree = self._parser.parse(cleaned_code)
            
            # Transform to AST
            ast_root = parse_tree
            
            # Analyze the AST
            visitor = MCodeAnalysisVisitor()
            if hasattr(ast_root, 'accept'):
                ast_root.accept(visitor)
            else:
                # Handle Lark Tree objects
                self._analyze_lark_tree(ast_root, visitor)
            
            # Create MCodeAST object
            ast = MCodeAST(
                connection_id=connection_id,
                raw_code=m_code,
                parsed_tree=self._tree_to_dict(parse_tree),
                variables=list(visitor.variables),
                functions_used=list(visitor.functions_used),
                data_sources=list(visitor.data_sources),
                parameters=list(visitor.parameters),
                steps=[
                    {
                        'step_name': step['step_name'],
                        'expression': step['expression'],
                        'depends_on': step['depends_on'],
                        'step_type': step['step_type']
                    }
                    for step in visitor.steps
                ]
            )
            
            parse_time = time.time() - start_time
            logger.debug(
                "M code parsing completed",
                connection_id=connection_id,
                parse_time=parse_time,
                functions_count=len(visitor.functions_used),
                variables_count=len(visitor.variables),
                steps_count=len(visitor.steps)
            )
            
            return ast
            
        except (LarkError, ParseError, UnexpectedInput) as e:
            logger.error("M code parsing failed", connection_id=connection_id, error=str(e))
            # Try to extract line/column information
            line_num = getattr(e, 'line', None)
            col_num = getattr(e, 'column', None)
            raise ParsingError(
                f"M code parsing failed: {e}",
                m_code=m_code,
                line_number=line_num,
                column_number=col_num
            )
        except Exception as e:
            logger.error("Unexpected error during M code parsing", connection_id=connection_id, error=str(e))
            raise ParsingError(f"Unexpected parsing error: {e}", m_code=m_code)
    
    def _preprocess_code(self, m_code: str) -> str:
        """
        Preprocess M code to handle common issues.
        
        Args:
            m_code: Raw M code
            
        Returns:
            Cleaned M code
        """
        # Remove BOM if present
        if m_code.startswith('\ufeff'):
            m_code = m_code[1:]
        
        # Normalize line endings
        m_code = m_code.replace('\r\n', '\n').replace('\r', '\n')
        
        # Handle common encoding issues
        m_code = m_code.replace('"', '"').replace('"', '"')
        m_code = m_code.replace(''', "'").replace(''', "'")
        
        return m_code
    
    def _analyze_lark_tree(self, tree: Tree, visitor: MCodeAnalysisVisitor) -> None:
        """
        Analyze a Lark Tree object using our visitor pattern.
        
        Args:
            tree: Lark Tree object
            visitor: Analysis visitor
        """
        # This is a fallback for when the transformer doesn't produce our AST nodes
        # We'll do basic analysis on the Lark tree structure
        
        def traverse_tree(node):
            if isinstance(node, Tree):
                # Handle different node types
                if node.data == 'identifier':
                    if node.children:
                        visitor.variables.add(str(node.children[0]))
                elif node.data == 'function_call':
                    # Extract function name from parent context
                    pass
                
                # Recursively traverse children
                for child in node.children:
                    traverse_tree(child)
            elif isinstance(node, Token):
                # Handle tokens
                pass
        
        traverse_tree(tree)
    
    def _tree_to_dict(self, tree: Union[Tree, Token, ASTNode]) -> Dict[str, Any]:
        """
        Convert parse tree to dictionary representation.
        
        Args:
            tree: Parse tree node
            
        Returns:
            Dictionary representation
        """
        if isinstance(tree, Tree):
            return {
                'type': tree.data,
                'children': [self._tree_to_dict(child) for child in tree.children]
            }
        elif isinstance(tree, Token):
            return {
                'type': 'token',
                'value': str(tree),
                'token_type': tree.type if hasattr(tree, 'type') else 'unknown'
            }
        elif isinstance(tree, ASTNode):
            return {
                'type': tree.node_type.value,
                'line': tree.line,
                'column': tree.column
            }
        else:
            return {
                'type': 'unknown',
                'value': str(tree)
            }
    
    async def extract_functions(self, ast: MCodeAST) -> List[str]:
        """
        Extract function calls from parsed AST.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            List of function names used in the code
        """
        try:
            return ast.functions_used
        except Exception as e:
            logger.error("Function extraction failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Function extraction failed: {e}")
    
    async def extract_data_sources(self, ast: MCodeAST) -> List[str]:
        """
        Extract data sources from parsed AST.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            List of data sources referenced in the code
        """
        try:
            return ast.data_sources
        except Exception as e:
            logger.error("Data source extraction failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Data source extraction failed: {e}")
    
    def validate_syntax(self, m_code: str) -> bool:
        """
        Validate M code syntax without full parsing.
        
        Args:
            m_code: M language code to validate
            
        Returns:
            True if syntax is valid
        """
        try:
            if not self._parser:
                return False
            
            cleaned_code = self._preprocess_code(m_code)
            self._parser.parse(cleaned_code)
            return True
        except Exception:
            return False
    
    async def get_complexity_metrics(self, ast: MCodeAST) -> Dict[str, Any]:
        """
        Calculate complexity metrics for M code.
        
        Args:
            ast: Parsed M code AST
            
        Returns:
            Dictionary with complexity metrics
        """
        try:
            metrics = {
                'function_count': len(ast.functions_used),
                'variable_count': len(ast.variables),
                'step_count': len(ast.steps),
                'data_source_count': len(ast.data_sources),
                'parameter_count': len(ast.parameters),
                'cyclomatic_complexity': self._calculate_cyclomatic_complexity(ast),
                'nesting_depth': self._calculate_nesting_depth(ast),
                'code_length': len(ast.raw_code),
                'line_count': ast.raw_code.count('\n') + 1
            }
            
            return metrics
        except Exception as e:
            logger.error("Complexity calculation failed", connection_id=ast.connection_id, error=str(e))
            raise ParsingError(f"Complexity calculation failed: {e}")
    
    def _calculate_cyclomatic_complexity(self, ast: MCodeAST) -> int:
        """Calculate cyclomatic complexity of M code."""
        # Basic implementation - count decision points
        complexity = 1  # Base complexity
        
        # Count if statements, try expressions, and logical operators
        code = ast.raw_code.lower()
        complexity += code.count(' if ')
        complexity += code.count(' try ')
        complexity += code.count(' and ')
        complexity += code.count(' or ')
        
        return complexity
    
    def _calculate_nesting_depth(self, ast: MCodeAST) -> int:
        """Calculate maximum nesting depth of M code."""
        # Basic implementation - count nested parentheses and brackets
        max_depth = 0
        current_depth = 0
        
        for char in ast.raw_code:
            if char in '([{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char in ')]}':
                current_depth = max(0, current_depth - 1)
        
        return max_depth