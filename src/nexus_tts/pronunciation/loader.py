import yaml
import os
import logging
from typing import Dict, Any, List

logger = logging.getLogger("TTS.Pronunciation.Loader")

class ResourceLoader:
    """
    Centralized loader for pronunciation YAML resources.
    Validates schema and caches parsed structures.
    """
    def __init__(self, resources_dir: str):
        self.resources_dir = resources_dir
        self._cache: Dict[str, Any] = {}

    def _validate_dictionary_schema(self, data: Any, filepath: str) -> bool:
        if not isinstance(data, dict):
            logger.error(f"Invalid schema in {filepath}: Root must be a dictionary.")
            return False
            
        for key, value in data.items():
            if isinstance(value, dict):
                if "pronunciation" not in value and "enabled" not in value:
                    logger.warning(f"Suspicious schema in {filepath} for key '{key}'. Missing standard fields.")
        return True

    def _validate_regex_schema(self, data: Any, filepath: str) -> bool:
        if not isinstance(data, list):
            logger.error(f"Invalid schema in {filepath}: Root must be a list of rules.")
            return False
            
        for idx, rule in enumerate(data):
            if not isinstance(rule, dict) or "pattern" not in rule or "replacement" not in rule:
                logger.error(f"Invalid schema in {filepath} at index {idx}: Must contain 'pattern' and 'replacement'.")
                return False
        return True

    def load_dictionary(self, filename: str) -> Dict[str, Any]:
        filepath = os.path.join(self.resources_dir, filename)
        if filepath in self._cache:
            return self._cache[filepath]
            
        if not os.path.exists(filepath):
            logger.warning(f"Pronunciation resource not found: {filepath}")
            return {}
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
            if not data:
                return {}
                
            if self._validate_dictionary_schema(data, filepath):
                self._cache[filepath] = data
                return data
                
        except Exception as e:
            logger.error(f"Error loading {filepath}: {e}")
            
        return {}
        
    def load_regex_rules(self, filename: str) -> List[Dict[str, str]]:
        filepath = os.path.join(self.resources_dir, filename)
        if filepath in self._cache:
            return self._cache[filepath]
            
        if not os.path.exists(filepath):
            logger.warning(f"Pronunciation resource not found: {filepath}")
            return []
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
            if not data:
                return []
                
            if self._validate_regex_schema(data, filepath):
                self._cache[filepath] = data
                return data
                
        except Exception as e:
            logger.error(f"Error loading {filepath}: {e}")
            
        return []
