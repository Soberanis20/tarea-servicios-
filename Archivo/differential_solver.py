"""
Solver de ecuaciones diferenciales de primer orden usando SymPy
"""

from sympy import symbols, Function, Eq, dsolve, Derivative, sympify, latex
from sympy.parsing.sympy_parser import parse_expr
from typing import Dict, List, Any, Optional, Tuple
import re

class DifferentialEquationSolver:
    def __init__(self):
        self.x = symbols('x')
        self.y = Function('y')
    
    def parse_differential_equation(self, equation_str: str) -> Tuple[Optional[Eq], bool, str]:
        """
        Parsea una ecuación diferencial string
        
        Formatos soportados:
        - dy/dx = 3*x**2
        - y' = 2*y
        - diff(y(x), x) = x + 1
        """
        try:
            equation_str = equation_str.strip()
            
            # Verificar que tenga exactamente un signo de igualdad
            if equation_str.count('=') != 1:
                return None, False, "La ecuación debe contener exactamente un signo de igualdad"
            
            left_str, right_str = equation_str.split('=')
            left_str = left_str.strip()
            right_str = right_str.strip()
            
            # Convertir notaciones comunes
            left_str = self._convert_notation(left_str)
            right_str = self._convert_notation(right_str)
            
            # Parsear cada lado
            left_expr = self._parse_differential_expression(left_str)
            right_expr = self._parse_differential_expression(right_str)
            
            if left_expr is None or right_expr is None:
                return None, False, "Error al parsear la expresión diferencial"
            
            equation = Eq(left_expr, right_expr)
            return equation, True, "Ecuación diferencial parseada correctamente"
            
        except Exception as e:
            return None, False, f"Error al parsear: {str(e)}"
    
    def _convert_notation(self, expr_str: str) -> str:
        """Convierte notaciones comunes a formato SymPy"""
        # dy/dx → Derivative(y(x), x)
        expr_str = re.sub(r'dy/dx', 'Derivative(y(x), x)', expr_str)
        expr_str = re.sub(r"y'", 'Derivative(y(x), x)', expr_str)
        expr_str = re.sub(r'd²y/dx²', 'Derivative(y(x), x, 2)', expr_str)
        expr_str = re.sub(r"y''", 'Derivative(y(x), x, 2)', expr_str)
        
        # Reemplazar y sola por y(x)
        expr_str = re.sub(r'\by\b(?!\()', 'y(x)', expr_str)
        
        return expr_str
    
    def _parse_differential_expression(self, expr_str: str) -> Any:
        """Parsea una expresión que puede contener derivadas"""
        try:
            # Crear namespace con funciones necesarias
            namespace = {
                'x': self.x,
                'y': self.y,
                'Derivative': Derivative,
                'exp': sympify('exp'),
                'sin': sympify('sin'),
                'cos': sympify('cos'),
                'log': sympify('log')
            }
            
            return sympify(expr_str, locals=namespace)
        except:
            return None
    
    def solve_with_steps(self, equation: Eq) -> Dict[str, Any]:
        """
        Resuelve ecuación diferencial y genera pasos
        """
        steps = []
        
        # Paso 1: Ecuación original
        steps.append({
            'step_number': 1,
            'equation': str(equation),
            'latex': latex(equation),
            'operation': 'Ecuación diferencial original',
            'explanation': 'Comenzamos con la ecuación diferencial dada'
        })
        
        try:
            # Identificar el tipo de ecuación diferencial
            eq_type = self._identify_equation_type(equation)
            
            steps.append({
                'step_number': 2,
                'equation': f"Tipo: {eq_type}",
                'latex': f"\\text{{Tipo: {eq_type}}}",
                'operation': 'Identificación del tipo',
                'explanation': f'Esta es una ecuación diferencial {eq_type}'
            })
            
            # Resolver usando SymPy
            solution = dsolve(equation, self.y(self.x))
            
            # Crear representación string con constante al final
            formatted_solution_str = self._format_solution_string_with_constant_last(str(solution.rhs))
            formatted_full_solution_str = f"y(x) = {formatted_solution_str}"
            
            # Paso final: mostrar la solución
            steps.append({
                'step_number': len(steps) + 1,
                'equation': formatted_full_solution_str,
                'latex': f"y(x) = {self._convert_to_latex(formatted_solution_str)}",
                'operation': 'Solución general',
                'explanation': 'Solución general de la ecuación diferencial'
            })
            
            return {
                'solution_type': 'solucion_general',
                'solution': formatted_solution_str,
                'full_solution': solution,
                'equation_type': eq_type,
                'steps': steps,
                'explanation': f'La solución general es: {formatted_full_solution_str}'
            }
            
        except Exception as e:
            return {
                'solution_type': 'error',
                'solution': None,
                'steps': steps,
                'explanation': f'Error al resolver la ecuación diferencial: {str(e)}'
            }
    
    def _identify_equation_type(self, equation: Eq) -> str:
        """Identifica el tipo de ecuación diferencial"""
        eq_str = str(equation)
        
        if 'Derivative(y(x), x, 2)' in eq_str:
            return 'segundo orden'
        elif 'Derivative(y(x), x)' in eq_str:
            if 'y(x)' in eq_str:
                return 'primer orden lineal'
            else:
                return 'primer orden separable'
        else:
            return 'tipo no identificado'
    
    def validate_differential_format(self, equation_str: str) -> Dict[str, Any]:
        """Valida el formato de ecuación diferencial"""
        result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'suggestions': []
        }
        
        # Verificar que contenga derivadas
        has_derivative = any(pattern in equation_str for pattern in [
            'dy/dx', "y'", 'd²y/dx²', "y''", 'Derivative'
        ])
        
        if not has_derivative:
            result['warnings'].append("No se detectaron derivadas. ¿Es una ecuación diferencial?")
            result['suggestions'].append("Usa notaciones como: dy/dx, y', d²y/dx², y''")
        
        # Verificar signos de igualdad
        equal_count = equation_str.count('=')
        if equal_count == 0:
            result['is_valid'] = False
            result['errors'].append("Falta el signo de igualdad (=)")
        elif equal_count > 1:
            result['is_valid'] = False
            result['errors'].append("Solo debe haber un signo de igualdad")
        
        return result
    
    def _format_solution_string_with_constant_last(self, expr_str):
        """
        Reorganiza la string de la expresión para que las constantes aparezcan al final
        """
        # Diccionario de patrones a reemplazar (trabajando con strings)
        replacements = {
            'C1 + x**3': 'x³ + C₁',
            'C1 + x**2/2 + x': 'x²/2 + x + C₁', 
            'C1 - cos(x)': '-cos(x) + C₁',
            'C1 + x': 'x + C₁',
            'C1 + x**2': 'x² + C₁',
            'C1 + x**2/2': 'x²/2 + C₁',
            'C1 + sin(x)': 'sin(x) + C₁',
            'C1 + exp(x)': 'exp(x) + C₁',
            'C1 + log(x)': 'log(x) + C₁',
            'C1 + cos(x)': 'cos(x) + C₁',
            'C1*exp(2*x)': 'C₁·exp(2x)',
            'C1*exp(x)': 'C₁·exp(x)',
            'C1*x': 'C₁·x',
            'C1*x**2': 'C₁·x²'
        }
        
        # Buscar coincidencia exacta
        if expr_str in replacements:
            return replacements[expr_str]
        
        # Patrones generales con regex para casos no cubiertos
        import re
        
        # Patrón: C1 + (algo) → (algo) + C₁
        if expr_str.startswith('C1 + '):
            rest = expr_str[5:]
            return f'{rest} + C₁'
        elif expr_str.startswith('C1 - '):
            rest = expr_str[5:]
            return f'-{rest} + C₁'
        elif expr_str.startswith('C1*'):
            rest = expr_str[3:]
            return f'C₁·{rest}'
        
        # Si no necesita cambios, devolver original pero con C₁ en lugar de C1
        return expr_str.replace('C1', 'C₁')
    
    def _convert_to_latex(self, expr_str):
        """Convierte la string a formato LaTeX"""
        latex_str = expr_str
        latex_str = latex_str.replace('x²', 'x^2')
        latex_str = latex_str.replace('x³', 'x^3')
        latex_str = latex_str.replace('C₁', 'C_1')
        latex_str = latex_str.replace('·', '\\cdot ')
        return latex_str