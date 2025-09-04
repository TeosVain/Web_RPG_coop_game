from abc import ABC, abstractmethod
from typing import List, Callable, Dict, Any


class BaseAction(ABC):
    """
    Базовый класс для всех игровых действий.
    Наследники должны определить:
    - список валидаторов
    - метод perform_action()
    """
    
    def __init__(self, session, data: Dict[str, Any]):
        self.session = session
        self.data = data
        self.validators: List[Callable[[Any, Dict[str, Any]], Dict[str, Any]]] = []
    
    def execute(self) -> Dict[str, Any]:
        """
        Выполняет:
        1. Проверку валидаторов
        2. Игровое действие
        3. Возвращает словарь результата
        """
        for validator in self.validators:
            result = validator(self.session, self.data)
            if not result.get("valid", False):
                return result
        
        action_result = self.perform_action()
        
        return action_result

    @abstractmethod
    def perform_action(self) -> Dict[str, Any]:
        """
        Собственно игровое действие.
        Должно вернуть словарь с ключом success и другими данными.
        """
        pass