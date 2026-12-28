package com.hbut.hospital.common;

import org.springframework.dao.DuplicateKeyException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BizException.class)
    public R biz(BizException e) {
        return R.fail(e.getCode(), e.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public R valid(MethodArgumentNotValidException e) {
        String msg = e.getBindingResult().getFieldError() == null
                ? "参数校验失败"
                : e.getBindingResult().getFieldError().getDefaultMessage();
        return R.fail(40001, msg);
    }

    @ExceptionHandler(DuplicateKeyException.class)
    public R duplicate(DuplicateKeyException e) {
        return R.fail(40901, "数据重复：可能已预约、账号/编号已存在或违反唯一约束");
    }

    @ExceptionHandler(Exception.class)
    public R all(Exception e) {
        return R.fail(50000, "服务异常：" + e.getMessage());
    }
}
