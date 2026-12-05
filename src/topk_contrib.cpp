// IPs destino que mas contribuyen a ||a-b||_1 entre dos trazas completas,
// con una caracterizacion del trafico de esas IPs (protocolo y puertos).
// Uso: bin/top_contributors <trazaA.bin> <trazaB.bin> <topN>
// Imprime CSV con la IP en formato decimal y los puertos mas frecuentes.
#include "record.h"
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <iostream>
#include <string>

struct Item {
    uint32_t ip;
    long long ca;
    long long cb;
    long long contrib;
};

struct Conteo {
    long long proto[256];
    std::unordered_map<uint16_t, long long> dport;
    std::unordered_map<uint16_t, long long> sport;
    Conteo() {
        for (int i = 0; i < 256; i++) proto[i] = 0;
    }
};

static std::string ip_texto(uint32_t ip) {
    char buf[32];
    snprintf(buf, sizeof(buf), "%u.%u.%u.%u",
             (ip >> 24) & 255u, (ip >> 16) & 255u, (ip >> 8) & 255u, ip & 255u);
    return buf;
}

static std::string puertos_top(const std::unordered_map<uint16_t, long long>& m, int cuantos) {
    std::vector<std::pair<long long, uint16_t>> v;
    for (std::unordered_map<uint16_t, long long>::const_iterator it = m.begin(); it != m.end(); it++) {
        v.push_back(std::make_pair(it->second, it->first));
    }
    std::sort(v.begin(), v.end(), [](const std::pair<long long, uint16_t>& x,
                                     const std::pair<long long, uint16_t>& y) {
        return x.first > y.first;
    });
    std::string s;
    char buf[64];
    int n = (cuantos < (int)v.size()) ? cuantos : (int)v.size();
    for (int i = 0; i < n; i++) {
        snprintf(buf, sizeof(buf), "%s%u:%lld", (i == 0 ? "" : "|"), v[i].second, v[i].first);
        s += buf;
    }
    if (s.empty()) s = "-";
    return s;
}

static std::string protocolos_texto(const long long proto[256]) {
    std::string s;
    char buf[64];
    for (int p = 0; p < 256; p++) {
        if (proto[p] == 0) continue;
        const char* nombre = (p == 6 ? "TCP" : p == 17 ? "UDP" : p == 1 ? "ICMP" : "OTRO");
        snprintf(buf, sizeof(buf), "%s%s(%d):%lld", (s.empty() ? "" : "|"), nombre, p, proto[p]);
        s += buf;
    }
    if (s.empty()) s = "-";
    return s;
}

static void recolectar(const char* path, const std::unordered_map<uint32_t, int>& indice,
                       std::vector<Conteo>& protoA, std::vector<Conteo>& protoB, bool esA) {
    FILE* f = fopen(path, "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << path << "\n";
        exit(1);
    }
    Record r;
    while (fread(&r, sizeof(Record), 1, f) == 1) {
        std::unordered_map<uint32_t, int>::const_iterator it = indice.find(r.dst);
        if (it == indice.end()) continue;
        std::vector<Conteo>& v = esA ? protoA : protoB;
        Conteo& c = v[it->second];
        c.proto[r.proto] = c.proto[r.proto] + 1;
        if (r.proto == 6 || r.proto == 17) {
            c.dport[r.dport] = c.dport[r.dport] + 1;
            c.sport[r.sport] = c.sport[r.sport] + 1;
        }
    }
    fclose(f);
}

int main(int argc, char** argv) {
    if (argc < 4) {
        std::cerr << "uso: " << argv[0] << " <trazaA.bin> <trazaB.bin> <topN>\n";
        return 1;
    }
    FILE* fA = fopen(argv[1], "rb");
    FILE* fB = fopen(argv[2], "rb");
    if (!fA) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    if (!fB) {
        std::cerr << "Error: no se pudo abrir " << argv[2] << "\n";
        return 1;
    }
    int topN = atoi(argv[3]);

    std::unordered_map<uint32_t, long long> a, b;
    Record r;
    long long NA = 0, NB = 0;
    while (fread(&r, sizeof(Record), 1, fA) == 1) {
        a[r.dst] = a[r.dst] + 1;
        NA++;
    }
    while (fread(&r, sizeof(Record), 1, fB) == 1) {
        b[r.dst] = b[r.dst] + 1;
        NB++;
    }
    fclose(fA);
    fclose(fB);

    std::vector<Item> items;
    for (std::unordered_map<uint32_t,long long>::iterator it = a.begin(); it != a.end(); it++) {
        long long ca = it->second;
        long long cb = 0;
        std::unordered_map<uint32_t,long long>::iterator itb = b.find(it->first);
        if (itb != b.end()) cb = itb->second;
        long long d = ca - cb;
        if (d < 0) d = -d;
        items.push_back({it->first, ca, cb, d});
    }
    for (std::unordered_map<uint32_t,long long>::iterator it = b.begin(); it != b.end(); it++) {
        if (a.find(it->first) != a.end()) continue;
        items.push_back({it->first, 0, it->second, it->second});
    }

    std::sort(items.begin(), items.end(), [](const Item& x, const Item& y) {
        return x.contrib > y.contrib;
    });

    int n = (topN < (int)items.size()) ? topN : (int)items.size();
    std::unordered_map<uint32_t, int> indice;
    long long total = 0;
    for (int i = 0; i < (int)items.size(); i++) {
        total += items[i].contrib;
        if (i < n) indice[items[i].ip] = i;
    }
    std::vector<Conteo> caA(n), caB(n);
    if (n > 0) {
        recolectar(argv[1], indice, caA, caB, true);
        recolectar(argv[2], indice, caA, caB, false);
    }

    printf("ip,ca,cb,contrib,protoA,protoB,tcpudp_dportA,tcpudp_dportB,tcpudp_sportA,tcpudp_sportB\n");
    for (int i = 0; i < n; i++) {
        printf("%s,%lld,%lld,%lld,%s,%s,%s,%s,%s,%s\n",
               ip_texto(items[i].ip).c_str(), items[i].ca, items[i].cb, items[i].contrib,
               protocolos_texto(caA[i].proto).c_str(),
               protocolos_texto(caB[i].proto).c_str(),
               puertos_top(caA[i].dport, 3).c_str(),
               puertos_top(caB[i].dport, 3).c_str(),
               puertos_top(caA[i].sport, 3).c_str(),
               puertos_top(caB[i].sport, 3).c_str());
    }
    std::cerr << "NA=" << NA << " NB=" << NB << " Ltotal=" << total << "\n";
    return 0;
}
