#include <iostream>
#include <cmath>
#include <string>
#include <vector>
#include <filesystem>
#include <algorithm>

#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"

#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"

namespace fs = std::filesystem;

// Função responsável por converter uma única imagem e aplicar transparência
bool converterImagem(const fs::path& inputPath, int targetR, int targetG, int targetB, double tolerancia) {
    int width, height, channels;
    unsigned char* img = stbi_load(inputPath.string().c_str(), &width, &height, &channels, 4);

    if (img == nullptr) {
        std::cerr << "Erro ao carregar a imagem: " << inputPath.filename() << std::endl;
        return false;
    }

    int totalPixels = width * height;

    for (int i = 0; i < totalPixels; ++i) {
        int index = i * 4;
        unsigned char r = img[index];
        unsigned char g = img[index + 1];
        unsigned char b = img[index + 2];

        double distancia = std::sqrt(
            std::pow(r - targetR, 2) +
            std::pow(g - targetG, 2) +
            std::pow(b - targetB, 2)
        );

        if (distancia <= tolerancia) {
            img[index + 3] = 0;   // Transparente
        } else {
            img[index + 3] = 255; // Opaco
        }
    }

    // Cria o caminho de saída mantendo o mesmo nome, mas trocando a extensão para .png
    fs::path outputPath = inputPath;
    outputPath.replace_extension(".png");

    bool sucesso = stbi_write_png(outputPath.string().c_str(), width, height, 4, img, width * 4);
    stbi_image_free(img);

    if (sucesso) {
        std::cout << "[OK] Convertido: " << inputPath.filename().string() 
                  << " -> " << outputPath.filename().string() << std::endl;
        return true;
    } else {
        std::cerr << "[ERRO] Falha ao salvar: " << outputPath.filename().string() << std::endl;
        return false;
    }
}

int main() {
    // Configurações da remoção de fundo (Branco por padrão)
    int targetR = 255;
    int targetG = 255;
    int targetB = 255;
    double tolerancia = 35.0;

    std::vector<fs::path> imagensJPG;

    // 1. Escaneia o diretório atual procurando arquivos .jpg e .jpeg
    for (const auto& entry : fs::directory_iterator(".")) {
        if (entry.is_regular_file()) {
            std::string ext = entry.path().extension().string();
            // Converte extensão para minúsculo para evitar problemas com .JPG maiúsculo
            std::transform(ext.begin(), ext.end(), ext.begin(), ::tolower);

            if (ext == ".jpg" || ext == ".jpeg") {
                imagensJPG.push_back(entry.path());
            }
        }
    }

    // Ordena os arquivos alfabeticamente
    std::sort(imagensJPG.begin(), imagensJPG.end());

    if (imagensJPG.empty()) {
        std::cout << "Nenhuma imagem .jpg ou .jpeg encontrada nesta pasta." << std::endl;
        return 0;
    }

    // 2. Enumera as imagens encontradas na tela
    std::cout << "=== Imagens JPG encontradas ===" << std::endl;
    for (size_t i = 0; i < imagensJPG.size(); ++i) {
        std::cout << "[" << (i + 1) << "] " << imagensJPG[i].filename().string() << std::endl;
    }
    std::cout << "[0] Converter TODAS as imagens" << std::endl;
    std::cout << "===============================" << std::endl;

    // 3. Aguarda a entrada do usuário
    int escolha = -1;
    std::cout << "Digite o numero da imagem para converter: ";
    std::cin >> escolha;

    // Valida a entrada e executa a conversão
    if (std::cin.fail() || escolha < 0 || escolha > static_cast<int>(imagensJPG.size())) {
        std::cout << "Opcao invalida. Encerrando." << std::endl;
        return 1;
    }

    std::cout << "\nProcessando..." << std::endl;

    if (escolha == 0) {
        for (const auto& imgPath : imagensJPG) {
            converterImagem(imgPath, targetR, targetG, targetB, tolerancia);
        }
    } else {
        converterImagem(imagensJPG[escolha - 1], targetR, targetG, targetB, tolerancia);
    }

    return 0;
}
