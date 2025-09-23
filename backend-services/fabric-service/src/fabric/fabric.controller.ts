import { Controller, Get, Post, Body, Param } from "@nestjs/common";
import { FabricService } from "./fabric.service";
import { ApiTags, ApiOperation } from "@nestjs/swagger";

@ApiTags("Fabrics")
@Controller("fabrics")
export class FabricController {
  constructor(private readonly fabricService: FabricService) {}

  @Post()
  @ApiOperation({ summary: "Create a new fabric" })
  async create(@Body() createFabricDto: any) {
    return this.fabricService.create(createFabricDto);
  }

  @Get(":id")
  @ApiOperation({ summary: "Get a fabric by ID" })
  async findOne(@Param("id") id: string) {
    return this.fabricService.findOne(id);
  }
}
