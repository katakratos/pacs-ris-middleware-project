"""
Ce module fournit des fonctions utilitaires pour la gestion de DICOM.
"""

import pydicom
from pydicom.dataset import Dataset
from typing import List, Dict, Optional, Union
import logging

# Configuration de la journalisation
logger = logging.getLogger(__name__)  # Utiliser le nom du module pour la journalisation

def create_dicom_dataset(elements: Dict[str, Union[str, int, float, List[Union[str, int, float]]]] ) -> Dataset:
    """
    Crée un Dataset pydicom à partir d'un dictionnaire d'éléments DICOM.

    Cette fonction gère la création de Datasets DICOM avec différents types de données,
    y compris les chaînes, les entiers, les flottants et les listes de ceux-ci.  Elle inclut
    une gestion des erreurs et une journalisation améliorées.

    Args:
        elements: Un dictionnaire où les clés sont des noms d'éléments DICOM (par exemple, 'PatientID',
                  'StudyInstanceUID') et les valeurs sont les valeurs des éléments.  Les valeurs
                  peuvent être des chaînes, des entiers, des flottants ou des listes de ces types.
                  Les clés doivent être des chaînes valides représentant des balises DICOM.

    Returns:
        Un Dataset pydicom nouvellement créé.

    Raises:
        TypeError: Si un type de données non pris en charge est rencontré.
        ValueError: Si la valeur d'un élément n'est pas valide.
        Exception: Pour toute autre erreur inattendue lors de la création du Dataset.
    """
    dataset = Dataset()
    for element_name, value in elements.items():
        try:
            tag = pydicom.tag.Tag(element_name)  # Convertit le nom de l'élément en tag DICOM
            if isinstance(value, str):
                dataset.add_new(tag, 'LO', value)  # Long String
            elif isinstance(value, int):
                dataset.add_new(tag, 'IS', str(value))  # Integer String
            elif isinstance(value, float):
                dataset.add_new(tag, 'DS', str(value))  # Decimal String
            elif isinstance(value, list):
                if all(isinstance(v, str) for v in value):
                    dataset.add_new(tag, 'SH', value)  # Short String
                elif all(isinstance(v, int) for v in value):
                    dataset.add_new(tag, 'IS', [str(v) for v in value])
                elif all(isinstance(v, float) for v in value):
                    dataset.add_new(tag, 'DS', [str(v) for v in value])
                else:
                    raise TypeError(f"Type de liste non pris en charge pour l'élément DICOM {element_name}")
            else:
                raise TypeError(f"Type de données non pris en charge pour l'élément DICOM {element_name}")
        except ValueError as ve:
            logger.error(f"Erreur de valeur pour l'élément DICOM {element_name}: {ve}")
            raise ValueError(f"Valeur invalide pour l'élément DICOM {element_name}: {ve}")
        except Exception as e:
            logger.error(f"Erreur inattendue lors de la création de l'élément DICOM {element_name}: {e}")
            raise Exception(f"Erreur lors de la création de l'élément DICOM {element_name}: {e}")
    return dataset



def validate_dicom_dataset(dataset: Dataset, required_elements: List[str]) -> bool:
    """
    Valide si un Dataset DICOM contient tous les éléments requis.

    Args:
        dataset: Le Dataset pydicom à valider.
        required_elements: Une liste de noms d'éléments DICOM requis.

    Returns:
        True si le Dataset contient tous les éléments requis, False sinon.
    """
    missing_elements = []
    for element_name in required_elements:
        try:
            tag = pydicom.tag.Tag(element_name)
            if tag not in dataset:
                missing_elements.append(element_name)
        except ValueError:
            logger.warning(f"Élément DICOM invalide '{element_name}' dans la liste des éléments requis.")
            # Nous ne considérons pas cela comme une erreur de validation bloquante.
        except Exception as e:
            logger.error(f"Erreur inattendue lors de la vérification de l'élément DICOM '{element_name}': {e}")
            return False  # Arrêt de la validation en cas d'erreur inattendue

    if missing_elements:
        logger.error(f"Éléments DICOM manquants : {missing_elements}")
        return False
    return True



def get_dicom_element(dataset: Dataset, element_name: str) -> Optional[Union[str, int, float, List[Union[str, int, float]]]]:
    """
    Récupère la valeur d'un élément DICOM à partir d'un Dataset.

    Args:
        dataset: Le Dataset pydicom à partir duquel récupérer l'élément.
        element_name: Le nom de l'élément DICOM à récupérer.

    Returns:
        La valeur de l'élément s'il est trouvé, sinon None.  Le type de retour peut être une chaîne,
        un int, un float ou une liste de chaînes/ints/floats, selon le type de l'élément DICOM.
    """
    try:
        tag = pydicom.tag.Tag(element_name)
        if tag in dataset:
            element = dataset[tag]
            if element.VR in ('LO', 'ST', 'LT', 'PN', 'SH'):  # String types
                return element.value
            elif element.VR in ('IS', 'UL', 'US', 'SL', 'SS'):  # Integer types
                if element.VM > 1:
                  return [int(x) for x in element.value]
                else:
                  return int(element.value)
            elif element.VR in ('DS', 'FD', 'FL'):  # Floating point types
                if element.VM > 1:
                    return [float(x) for x in element.value]
                else:
                    return float(element.value)
            else:
                logger.warning(f"Type de valeur DICOM non géré ({element.VR}) pour l'élément {element_name}")
                return None
        else:
            return None
    except ValueError:
        logger.error(f"Élément DICOM invalide '{element_name}' lors de la récupération de la valeur.")
        return None
    except Exception as e:
        logger.error(f"Erreur inattendue lors de la récupération de l'élément DICOM '{element_name}': {e}")
        return None



def convert_to_list(value: Union[str, int, float, List[Union[str, int, float]]]) -> List[Union[str, int, float]]:
    """
    Convertit une valeur DICOM en une liste. Si la valeur est déjà une liste, elle est retournée telle quelle.
    Si la valeur est un scalaire, elle est placée dans une nouvelle liste.

    Args:
        value: La valeur à convertir.  Peut être une chaîne, un int, un float ou une liste de ces types.

    Returns:
        Une liste contenant la valeur.
    """
    if isinstance(value, list):
        return value
    else:
        return [value]

