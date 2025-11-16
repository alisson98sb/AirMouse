# 🖐️ AirControl  
### Sistema de Controle do Mouse por Gestos — Touchless Interaction Powered by Computer Vision

O **AirControl** é um sistema inovador que permite controlar o mouse do computador utilizando apenas **gestos da mão**, sem a necessidade de dispositivos físicos.  
Desenvolvido com técnicas de **Visão Computacional** e **Inteligência Artificial**, o projeto tem como objetivo oferecer uma experiência mais acessível, intuitiva e futurista para navegação no sistema operacional.

---

## 🎯 Objetivo do Projeto

Criar uma solução capaz de substituir (total ou parcialmente) o mouse tradicional, possibilitando:

- Movimentar o cursor apenas com gestos da mão  
- Realizar cliques com gesto de “pinça” (polegar + indicador)  
- Controlar a interface do computador de forma touchless  
- Ser uma ferramenta real de **acessibilidade** para pessoas com limitações motoras  
- Explorar novas formas naturais de interação humano-máquina  

---

## 🚀 Principais Funcionalidades

- 🖱️ **Movimentação do mouse** baseada na posição da mão detectada pela webcam  
- 👌 **Clique por gesto de pinça** (distância entre dedos analisada em tempo real)  
- 🔁 **Inversão esquerda-direita** para comportamento natural na webcam  
- 🎥 Reconhecimento robusto de mão com MediaPipe  
- ⚡ Baixa latência com execução 100% local  
- 🔌 Não requer internet nem hardware especializado  

---

## 🧠 Tecnologias Utilizadas

| Tecnologia | Função |
|-----------|--------|
| **Python 3.9** | Linguagem principal do projeto |
| **OpenCV** | Captura de vídeo e manipulação de imagem |
| **MediaPipe Hands** | Rastreamento preciso das mãos e landmarks |
| **NumPy** | Cálculos matemáticos e interpolações |
| **PyAutoGUI** | Simulação de cursor e cliques do mouse |

---

## 📦 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/aircontrol.git
cd aircontrol
