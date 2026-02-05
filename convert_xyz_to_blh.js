#!/usr/bin/env node

/**
 * 批量转换 WGS84 ECEF (XYZ) 到 BLH (经纬度)
 * 使用 proj4-skill 的 batchXyzToBLH 函数
 */

const fs = require('fs');
const path = require('path');

// 引入 proj4-skill 的转换函数
const { batchXyzToBLH } = require('C:/Users/jsy96/.claude/skills/proj4-Skill/index');

/**
 * 读取 WGS84 ECEF 文件
 * 格式: elapsed_seconds datetime X_m Y_m Z_m Xv_m_s Yv_m_s Zv_m_s
 */
function readEcefFile(filePath) {
    const content = fs.readFileSync(filePath, 'utf-8');
    const lines = content.trim().split('\n');

    const data = [];
    const headers = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (!line) continue;

        const parts = line.split('\t');

        // 第一行是表头
        if (i === 0) {
            headers.push(...parts);
            continue;
        }

        // 解析数据行
        if (parts.length >= 5) {
            data.push({
                elapsed_sec: parts[0],
                datetime: parts[1],
                x: parseFloat(parts[2]),
                y: parseFloat(parts[3]),
                z: parseFloat(parts[4])
            });
        }
    }

    return { headers, data };
}

/**
 * 写入 BLH 文件
 * 格式: elapsed_seconds datetime lat_deg lon_deg height_m
 */
function writeBlhFile(filePath, data) {
    const lines = ['elapsed_seconds\tdatetime\tlat_deg\tlon_deg\theight_m'];

    for (const row of data) {
        lines.push(`${row.elapsed_sec}\t${row.datetime}\t${row.lat.toFixed(10)}\t${row.lon.toFixed(10)}\t${row.height.toFixed(6)}`);
    }

    fs.writeFileSync(filePath, lines.join('\n'), 'utf-8');
}

/**
 * 批量转换
 */
function convertFile(inputFile, outputFile) {
    console.log(`读取文件: ${inputFile}`);

    // 读取输入文件
    const { data } = readEcefFile(inputFile);
    console.log(`共 ${data.length} 条数据`);

    // 准备坐标数组
    const xyzArray = data.map(row => [row.x, row.y, row.z]);

    console.log('开始转换...');

    // 批量转换
    const result = batchXyzToBLH(xyzArray);

    if (!result.success) {
        console.error('转换失败:', result.error);
        process.exit(1);
    }

    console.log(`转换完成，共 ${result.count} 条`);

    // 合并结果
    const outputData = data.map((row, index) => {
        const blh = result.results[index];
        return {
            elapsed_sec: row.elapsed_sec,
            datetime: row.datetime,
            lat: blh.lat,
            lon: blh.lon,
            height: blh.height
        };
    });

    // 写入输出文件
    writeBlhFile(outputFile, outputData);
    console.log(`输出文件: ${outputFile}`);

    // 显示第一条结果
    console.log('\n第一条数据:');
    console.log(`  输入: X=${data[0].x.toFixed(3)}, Y=${data[0].y.toFixed(3)}, Z=${data[0].z.toFixed(3)}`);
    console.log(`  输出: lat=${outputData[0].lat.toFixed(8)}°, lon=${outputData[0].lon.toFixed(8)}°, height=${outputData[0].height.toFixed(3)}m`);
}

// 主程序
if (process.argv.length < 4) {
    console.log('用法: node convert_xyz_to_blh.js <input_file> <output_file>');
    console.log('  input_file: WGS84 ECEF 文件 (格式: elapsed_seconds datetime X Y Z ...)');
    console.log('  output_file: 输出 BLH 文件 (格式: elapsed_seconds datetime lat lon height)');
    process.exit(1);
}

const inputFile = process.argv[2];
const outputFile = process.argv[3];

convertFile(inputFile, outputFile);
