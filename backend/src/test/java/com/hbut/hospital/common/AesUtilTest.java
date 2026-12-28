package com.hbut.hospital.common;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class AesUtilTest {

    @Test
    void encryptThenDecrypt() throws Exception {
        AesUtil aes = new AesUtil("unit-test-aes-key");
        String plain = "头痛三天，无发热";
        String cipher = aes.encrypt(plain);
        assertNotEquals(plain, cipher);
        assertEquals(plain, aes.decrypt(cipher));
    }

    @Test
    void randomIvProducesDifferentCipher() throws Exception {
        AesUtil aes = new AesUtil("unit-test-aes-key");
        assertNotEquals(aes.encrypt("same"), aes.encrypt("same"));
    }
}
