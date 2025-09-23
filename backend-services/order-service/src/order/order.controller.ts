import { Controller, Get, Post, Body, Param } from "@nestjs/common";
import { OrderService } from "./order.service";
import { ApiTags, ApiOperation } from "@nestjs/swagger";

@ApiTags("Orders")
@Controller("orders")
export class OrderController {
  constructor(private readonly orderService: OrderService) {}

  @Post()
  @ApiOperation({ summary: "Create a new order" })
  async createOrder(@Body() createOrderDto: any) {
    return this.orderService.create(createOrderDto);
  }

  @Get(":id")
  @ApiOperation({ summary: "Get an order by ID" })
  async findOne(@Param("id") id: string) {
    return this.orderService.findOne(id);
  }
}
