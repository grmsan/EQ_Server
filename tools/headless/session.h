#pragma once

#include "../../common/net/reliable_stream_connection.h"
#include <string>
#include <unordered_map>

struct Session {
    std::string password, key, character = "Devplaya";
    uint32_t account_id = 0;
    uint16_t zone_port = 0;
    bool allow_create = false;
    bool advance = false, failed = false;
    std::shared_ptr<EQ::Net::ReliableStreamConnection> connection;
    std::unordered_map<std::string, uint16_t> opcodes;

    void send(EQ::Net::DynamicPacket& p);
    void send(const std::string& op, const void* payload = nullptr, size_t length = 0);
    bool is(const EQ::Net::Packet& p, const std::string& op) const;
    void log(const std::string& message) const;
    void fail(const std::string& message);
    void next() { advance = true; }
};

void Login(Session&, const EQ::Net::Packet&);
void World(Session&, const EQ::Net::Packet&);
void Zone(Session&, const EQ::Net::Packet&);
void ZoneTick(Session&);
