#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Date::Simple('date','today','ymd');
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Std::Query;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cnt::Config;
use Cnt::Movimiento;
use Std::HTMLObject;
use Tango::Recibo;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lismovimientos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_movimiento_input	= $param->getparam("id");
my $id_contenedor_input	= $param->getparam("id_cont");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglomovimientos ;
my $cantmovimientos = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formlismovimientos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			#==== Campo Tipo de Movimiento
			my $v_combo_tipo_mov 		= Std::ComboTabla->new($conexionbd->conexion(),'tipo_mov', 'cnt_cod_movimientos WHERE id_linea =' 
															. $Cnt::Config::linea . ' ' , 'tipo_mov', 'tipo_mov_descrip', $forminput->getfield('tipo_mov'),'','');
			##my $v_combo_tipo_mov 		= &armocomboTipoMovimiento('tipo_mov',$forminput->getfield('tipo_mov'));
			$camposform->{'tipo_mov'}	= $v_combo_tipo_mov->gethtml('Y');
			

			#==== Campo fecha_desde
			my $f_today = today();
			my $mes	= "";
			
			if ( $f_today->month <= 9) 
				{ $mes = '0' . $f_today->month; }
			else	
				{ $mes = $f_today->month; }
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value','01-' . $mes . '-' . $f_today->year);
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'}	= $campoaux->gethtml();
			
			#==== Campo fecha hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));			
			

			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Movimientos');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgilismovimientos . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		    if ( $id_contenedor_input eq ""){
				($arreglomovimientos, $cantmovimientos) = ObtengoInfoMovimientos($forminput);
				if ( $forminput->getfield('salida') eq "PT")
					{$pantalla=&listoMovimientos($arreglomovimientos, $cantmovimientos);}
				else  
					{$pantalla=&ImprimoListadoMovimientos($arreglomovimientos, $cantmovimientos);}
			}else{
				($arreglomovimientos, $cantmovimientos) = ObtengoInfoMovimientosContenedor($id_contenedor_input);	
				$pantalla=&listoMovimientos($arreglomovimientos, $cantmovimientos);
			}
		}	
            
	else
		{ $pantalla = "Acción Inválida";}
	
	if ($action eq "listar" and $forminput->getfield('salida') eq "EX") {
	
	    print $pantalla ;

	} else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Movimientos');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}


sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}

sub ImprimoListadoMovimientos(){
    
    my $arreglomovimientos  = shift;
    my $cantmovimientos     = shift;
    
 
    my $txt_listado     = "";
    my $sep_campo		= "\t";
	my $sep_registro	= "\n";
	
	
    $txt_listado    .= armoEncabezadoExcel($sep_campo, $sep_registro );
	$txt_listado    .= $sep_registro;
	
	for (my $x_operacion=0; $x_operacion<$cantmovimientos; $x_operacion++)
	 { 	
	   $txt_listado	.= $arreglomovimientos->[$x_operacion]{'tipo_mov'}           . $sep_campo;
	   $txt_listado	.= $arreglomovimientos->[$x_operacion]{'linea_descrip'}      . $sep_campo;
       $txt_listado	.= $arreglomovimientos->[$x_operacion]{'fecha_mov'}  . $sep_campo;
       
       
		$txt_listado	.= $sep_registro;
	}
   	
   $txt_listado	.= $sep_registro;	
    		
   return $txt_listado;
    	
	
}
sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "MOVIMIENTOS"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    
    $txt_encabezado .= "Tipo Mov"	    	. $p_sep_campo ;
	$txt_encabezado .= "Linea"	    		. $p_sep_campo ;
	$txt_encabezado .= "Fecha Mov"	        . $p_sep_campo ;
	
	
	
	return $txt_encabezado;		
}


sub ObtengoInfoMovimientos(){
     my $forminput   = shift;
     
     my $fechaaux = Std::Fecha->new();
     
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
    my $queryst = "";
    
    $queryst.="SELECT ";
	$queryst.=" 		mc.nro_mov ";
	$queryst.=" 	, 	mc.id_linea ";
	$queryst.=" 	, 	l.linea_name as linea_descrip ";
	$queryst.=" 	, 	mc.tipo_mov ";
	$queryst.=" 	, 	cdm.tipo_mov_descrip as tmov_descrip , ";
	$queryst.= $fechaaux->getSqlServerSelect('mc.fecha_mov', 'fecha_mov') . ", ";
	$queryst.=" 	 	mc.origen ";
	$queryst.="FROM cnt_mov_containers_cab  mc, ";
	$queryst.=" 	cnt_lines  l, ";
	$queryst.=" 	cnt_cod_movimientos cdm ";
	$queryst.="WHERE mc.tipo_mov	= cdm.tipo_mov ";
	$queryst.="  AND mc.id_linea	= l.id_line ";
	
	## Filtros
	if ($forminput->getfield('tipo_mov') ne "")
		{$queryst.="  AND mc.tipo_mov = '" . $forminput->getfield('tipo_mov') . "' " ;}
	
	if ($forminput->getfield('fecha_desde') ne "")
		{$queryst.="  AND mc.fecha_mov >= CONVERT(datetime, '" . $fecha_desde->getFecha('DB') . "') ";}

	if ($forminput->getfield('fecha_hasta') ne "")
		{$queryst.="  AND mc.fecha_mov <= CONVERT(datetime, '" . $fecha_hasta->getFecha('DB') . "') ";}
					
	$queryst.=" ORDER BY mc.nro_mov ";
    
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Movimientos Filtro query: ' . $queryst . '  <br>');                         
	my $querymovimientos	= Std::Query->new($conexionbd->conexion());
	$querymovimientos->querymultiple($queryst);
	my $arreglomovimientos	= $querymovimientos->getfilas();		   
	my $cantmovimientos		= $querymovimientos->getcantfilas();
	
	
	return ($arreglomovimientos, $cantmovimientos);  
}     


sub ObtengoInfoMovimientosContenedor(){
     my $id_container   = shift;
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	$queryst.=" 		mc.nro_mov ";
	$queryst.=" 	, 	mc.id_linea ";
	$queryst.=" 	, 	l.linea_name as linea_descrip ";
	$queryst.=" 	, 	mc.tipo_mov ";
	$queryst.=" 	, 	cdm.tipo_mov_descrip as tmov_descrip , ";
	$queryst.= $fechaaux->getSqlServerSelect('mc.fecha_mov', 'fecha_mov') . ", ";
	$queryst.=" 	 	mc.origen ";
	$queryst.="FROM cnt_mov_containers_cab  mc, cnt_mov_containers_det md, ";
	$queryst.=" 	cnt_lines  l, ";
	$queryst.=" 	cnt_cod_movimientos cdm ";
	$queryst.="WHERE mc.tipo_mov	= cdm.tipo_mov ";
	$queryst.="  AND mc.id_linea	= l.id_line ";
	$queryst.="  AND mc.nro_mov		= md.nro_mov ";
	$queryst.="  AND md.id_container	= '" . $id_container . "' ";
	$queryst.=" ORDER BY mc.nro_mov ";
    
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Movimientos x contenedor query: ' . $queryst . '  <br>');                         
	my $querymovimientos	= Std::Query->new($conexionbd->conexion());
	$querymovimientos->querymultiple($queryst);
	my $arreglomovimientos	= $querymovimientos->getfilas();		   
	my $cantmovimientos		= $querymovimientos->getcantfilas();
	
	
	return ($arreglomovimientos, $cantmovimientos);  
}     

###########################################
# Listado Completo de los Movimientos
###########################################
sub listoMovimientos(){
    
    my $arreglomovimientos  = shift;
    my $cantmovimientos     = shift;      
    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Tipo Movimiento
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_mov');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Mov.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo Movimiento
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_mov');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo Movimiento');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Linea
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_linea');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Línea');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Fecha Movimiento
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_mov');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.movimiento');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	$listado_html .= "</tr>\n";
						
		    for (my $x_index=0; $x_index<$cantmovimientos; $x_index++)
			 {
				my $movimiento	= Cnt::Movimiento->new($conexionbd->conexion(), $arreglomovimientos->[$x_index]{'nro_mov'});
				
			    $listado_html .= "<tr>\n";
				
				#==== Detalle de la Columna tipo_mov
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_mov_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$arreglomovimientos->[$x_index]{'nro_mov'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna tipo_mov
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tipo_mov_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglomovimientos->[$x_index]{'tmov_descrip'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna linea
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','linea_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglomovimientos->[$x_index]{'linea_descrip'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				#==== Detalle de la Columna fecha Movimiento
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_mov_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglomovimientos->[$x_index]{'fecha_mov'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$movimiento->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	

			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantmovimientos == 0)
				{$listado_html = "No hay Movimientos.";}
			
	return $listado_html;
		
}
				
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}
1;
