"use strict";
const blocked = () => { throw new Error("OFFLINE_TEST_NETWORK_BLOCKED"); };
require("node:net").Socket.prototype.connect = blocked;
require("node:tls").connect = blocked;
for (const protocol of ["node:http", "node:https"]) {
 const m = require(protocol); m.request = blocked; m.get = blocked;
}
globalThis.fetch = blocked;
const mongoose = require("mongoose");
mongoose.connect = blocked;
mongoose.createConnection = blocked;
mongoose.set("bufferCommands", false);
