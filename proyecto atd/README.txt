# Rastreador de Oportunidades Inmobiliarias

Sistema cliente-servidor en Python con sockets TCP (`127.0.0.1:5000`) que extrae anuncios en tiempo real de TodoPisos y Housfy, filtra y homogeneiza zonas con Pandas y detecta oportunidades (>=10% por debajo de la media de su zona).

## Instalación
```bash
pip install -r requirements.txt