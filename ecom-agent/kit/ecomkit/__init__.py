"""ecomkit — boîte à outils déterministe de l'agent e-commerce.

Principe : tout calcul, validation ou appel API passe par ce code testé,
jamais par une estimation du modèle. Les écritures distantes sont en
dry-run par défaut et exigent --apply.
"""
__version__ = "1.0.0"
